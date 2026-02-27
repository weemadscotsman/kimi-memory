"""
Kimi Memory System - Core Memory Engine
Handles vector storage, semantic search, and memory persistence
"""

import os
import json
import hashlib
import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass, asdict
import chromadb
from chromadb.config import Settings


@dataclass
class MemoryEntry:
    """Single memory entry"""
    id: str
    content: str
    source: str  # 'chat_log', 'conversation', 'file', 'user_defined'
    timestamp: str
    metadata: Dict[str, Any]
    importance: float = 1.0  # 0.0 - 2.0, higher = more important
    
    def to_dict(self) -> Dict:
        return asdict(self)


class MemoryChunker:
    """Chunks large text/documents into embeddable pieces"""
    
    def __init__(self, chunk_size: int = 1000, overlap: int = 200):
        self.chunk_size = chunk_size
        self.overlap = overlap
    
    def chunk_text(self, text: str, source_id: str = "") -> List[Dict]:
        """Split text into overlapping chunks"""
        chunks = []
        start = 0
        chunk_num = 0
        
        while start < len(text):
            end = start + self.chunk_size
            chunk = text[start:end]
            
            # Generate unique ID for chunk
            chunk_id = hashlib.md5(f"{source_id}_{chunk_num}_{chunk[:50]}".encode()).hexdigest()
            
            chunks.append({
                "id": chunk_id,
                "content": chunk.strip(),
                "start_pos": start,
                "end_pos": end,
                "chunk_num": chunk_num
            })
            
            start = end - self.overlap
            chunk_num += 1
            
        return chunks
    
    def chunk_json_chat_log(self, json_data: List[Dict], source_file: str) -> List[Dict]:
        """Chunk OpenAI-style chat log JSON"""
        chunks = []
        
        for idx, conversation in enumerate(json_data):
            # Handle different chat log formats
            messages = conversation.get('messages', conversation.get('conversation', []))
            if not messages and 'mapping' in conversation:
                # Handle newer format with mapping
                messages = self._extract_from_mapping(conversation['mapping'])
            
            # Create context window of messages
            context_window = []
            for msg in messages:
                role = msg.get('role', msg.get('author', 'unknown'))
                content = msg.get('content', '')
                if isinstance(content, dict):
                    content = content.get('parts', [content.get('text', '')])[0]
                
                context_window.append(f"[{role}]: {content}")
            
            full_conversation = "\n".join(context_window)
            
            # Chunk if too long
            if len(full_conversation) > self.chunk_size:
                sub_chunks = self.chunk_text(full_conversation, f"{source_file}_{idx}")
                for sc in sub_chunks:
                    sc['metadata'] = {
                        'source_file': source_file,
                        'conversation_idx': idx,
                        'conversation_title': conversation.get('title', 'Untitled'),
                        'create_time': conversation.get('create_time', ''),
                        'update_time': conversation.get('update_time', '')
                    }
                chunks.extend(sub_chunks)
            else:
                chunk_id = hashlib.md5(f"{source_file}_{idx}".encode()).hexdigest()
                chunks.append({
                    'id': chunk_id,
                    'content': full_conversation,
                    'chunk_num': 0,
                    'metadata': {
                        'source_file': source_file,
                        'conversation_idx': idx,
                        'conversation_title': conversation.get('title', 'Untitled'),
                        'create_time': conversation.get('create_time', ''),
                        'update_time': conversation.get('update_time', '')
                    }
                })
        
        return chunks
    
    def _extract_from_mapping(self, mapping: Dict) -> List[Dict]:
        """Extract messages from newer OpenAI mapping format"""
        messages = []
        for node_id, node in mapping.items():
            if node and 'message' in node and node['message']:
                msg = node['message']
                messages.append({
                    'role': msg.get('author', {}).get('role', 'unknown'),
                    'content': msg.get('content', {}).get('parts', [''])[0] if isinstance(msg.get('content'), dict) else str(msg.get('content', ''))
                })
        return messages


class MemoryEngine:
    """Main memory engine with ChromaDB backend"""
    
    def __init__(self, profile_name: str = "default", base_path: str = None):
        self.profile_name = profile_name
        self.base_path = Path(base_path) if base_path else Path(__file__).parent.parent
        
        # Setup ChromaDB
        self.db_path = self.base_path / "profiles" / profile_name / "chroma_db"
        self.db_path.mkdir(parents=True, exist_ok=True)
        
        self.client = chromadb.PersistentClient(
            path=str(self.db_path),
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=f"kimi_memory_{profile_name}",
            metadata={"hnsw:space": "cosine"}
        )
        
        self.chunker = MemoryChunker()
        
        # Stats
        self.stats = {
            "total_memories": self.collection.count(),
            "last_access": datetime.datetime.now().isoformat()
        }
    
    def add_memory(self, content: str, source: str = "conversation", 
                   metadata: Dict = None, importance: float = 1.0) -> str:
        """Add a single memory entry"""
        memory_id = hashlib.md5(f"{content}_{datetime.datetime.now()}".encode()).hexdigest()
        timestamp = datetime.datetime.now().isoformat()
        
        meta = {
            "source": source,
            "timestamp": timestamp,
            "importance": importance,
            **(metadata or {})
        }
        
        self.collection.add(
            documents=[content],
            ids=[memory_id],
            metadatas=[meta]
        )
        
        self.stats["total_memories"] += 1
        return memory_id
    
    def add_memories_batch(self, entries: List[MemoryEntry]):
        """Add multiple memory entries at once"""
        if not entries:
            return
            
        documents = [e.content for e in entries]
        ids = [e.id for e in entries]
        metadatas = [{
            "source": e.source,
            "timestamp": e.timestamp,
            "importance": e.importance,
            **e.metadata
        } for e in entries]
        
        self.collection.add(
            documents=documents,
            ids=ids,
            metadatas=metadatas
        )
        
        self.stats["total_memories"] += len(entries)
    
    def search(self, query: str, n_results: int = 5, 
               source_filter: str = None) -> List[Dict]:
        """Semantic search through memories"""
        where_clause = {"source": source_filter} if source_filter else None
        
        results = self.collection.query(
            query_texts=[query],
            n_results=n_results,
            where=where_clause
        )
        
        memories = []
        for i in range(len(results['ids'][0])):
            memories.append({
                'id': results['ids'][0][i],
                'content': results['documents'][0][i],
                'metadata': results['metadatas'][0][i],
                'distance': results['distances'][0][i] if 'distances' in results else None
            })
        
        return memories
    
    def get_recent(self, n: int = 10) -> List[Dict]:
        """Get most recent memories"""
        # Get all and sort by timestamp
        all_memories = self.collection.get()
        
        memories = []
        for i in range(len(all_memories['ids'])):
            memories.append({
                'id': all_memories['ids'][i],
                'content': all_memories['documents'][i],
                'metadata': all_memories['metadatas'][i]
            })
        
        # Sort by timestamp descending
        memories.sort(
            key=lambda x: x['metadata'].get('timestamp', ''),
            reverse=True
        )
        
        return memories[:n]
    
    def get_important(self, min_importance: float = 1.5, n: int = 10) -> List[Dict]:
        """Get important memories"""
        results = self.collection.get(
            where={"importance": {"$gte": min_importance}}
        )
        
        memories = []
        for i in range(len(results['ids'])):
            memories.append({
                'id': results['ids'][i],
                'content': results['documents'][i],
                'metadata': results['metadatas'][i]
            })
        
        # Sort by importance
        memories.sort(
            key=lambda x: x['metadata'].get('importance', 1.0),
            reverse=True
        )
        
        return memories[:n]
    
    def ingest_chat_log(self, json_file_path: str, progress_callback: Callable = None) -> int:
        """Ingest a chat log JSON file"""
        file_path = Path(json_file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"Chat log not found: {json_file_path}")
        
        # Load JSON
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Handle different formats
        if isinstance(data, dict):
            conversations = data.get('conversations', [data])
        else:
            conversations = data
        
        # Chunk the data
        chunks = self.chunker.chunk_json_chat_log(conversations, file_path.name)
        
        # Convert to memory entries
        entries = []
        for chunk in chunks:
            entry = MemoryEntry(
                id=chunk['id'],
                content=chunk['content'],
                source='chat_log',
                timestamp=chunk['metadata'].get('create_time', datetime.datetime.now().isoformat()),
                metadata=chunk['metadata'],
                importance=1.2  # Chat logs slightly more important
            )
            entries.append(entry)
        
        # Batch insert in chunks
        batch_size = 100
        total_batches = (len(entries) + batch_size - 1) // batch_size
        
        for i in range(0, len(entries), batch_size):
            batch = entries[i:i + batch_size]
            self.add_memories_batch(batch)
            
            if progress_callback:
                progress_callback(i + len(batch), len(entries), (i // batch_size) + 1, total_batches)
        
        return len(entries)
    
    def delete_memory(self, memory_id: str):
        """Delete a specific memory"""
        self.collection.delete(ids=[memory_id])
        self.stats["total_memories"] -= 1
    
    def clear_all(self):
        """Clear all memories (USE WITH CAUTION)"""
        self.client.delete_collection(name=f"kimi_memory_{self.profile_name}")
        self.collection = self.client.get_or_create_collection(
            name=f"kimi_memory_{self.profile_name}",
            metadata={"hnsw:space": "cosine"}
        )
        self.stats["total_memories"] = 0
    
    def get_context_for_prompt(self, query: str = None, n_memories: int = 5) -> str:
        """Get formatted context for LLM prompt"""
        if query:
            memories = self.search(query, n_results=n_memories)
        else:
            # Get mix of recent and important
            recent = self.get_recent(n=n_memories // 2)
            important = self.get_important(n=n_memories // 2)
            memories = recent + important
        
        if not memories:
            return ""
        
        context_parts = ["\n=== RELEVANT MEMORIES ==="]
        for mem in memories:
            meta = mem['metadata']
            source = meta.get('source', 'unknown')
            timestamp = meta.get('timestamp', 'unknown')[:10]  # Just date
            context_parts.append(f"\n[{source} | {timestamp}]\n{mem['content'][:500]}...")
        
        context_parts.append("\n=== END MEMORIES ===\n")
        return "\n".join(context_parts)
    
    def save_session_summary(self, session_content: str, session_id: str = None):
        """Save a summary of the current session"""
        if not session_id:
            session_id = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        
        self.add_memory(
            content=session_content,
            source="session_summary",
            metadata={"session_id": session_id},
            importance=1.5  # Session summaries are important
        )


if __name__ == "__main__":
    # Test the engine
    engine = MemoryEngine("test")
    
    # Add test memory
    mid = engine.add_memory(
        "Test memory content",
        source="test",
        metadata={"test": True}
    )
    print(f"Added memory: {mid}")
    
    # Search
    results = engine.search("test")
    print(f"Search results: {len(results)}")
    
    # Get context
    context = engine.get_context_for_prompt("test query")
    print(f"Context length: {len(context)}")
