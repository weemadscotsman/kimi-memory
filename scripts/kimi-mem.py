#!/usr/bin/env python3
"""
Kimi Memory CLI Wrapper
Loads memories automatically and provides memory commands
"""

import os
import sys
import json
import argparse
import subprocess
from pathlib import Path
from datetime import datetime
from typing import Optional

# Add core to path
sys.path.insert(0, str(Path(__file__).parent.parent / "core"))
from memory_engine import MemoryEngine


class KimiMemoryCLI:
    """CLI wrapper with memory integration"""
    
    def __init__(self):
        self.base_path = Path(__file__).parent.parent
        self.config_path = self.base_path / "config" / "profiles.json"
        self.config = self._load_config()
        self.profile_name = self.config.get("active_profile", "default")
        self.engine: Optional[MemoryEngine] = None
        
    def _load_config(self) -> dict:
        """Load configuration"""
        if self.config_path.exists():
            with open(self.config_path, 'r') as f:
                return json.load(f)
        return {"active_profile": "default", "profiles": {}}
    
    def _save_config(self):
        """Save configuration"""
        with open(self.config_path, 'w') as f:
            json.dump(self.config, f, indent=2)
    
    def init_engine(self):
        """Initialize memory engine"""
        if self.engine is None:
            self.engine = MemoryEngine(
                profile_name=self.profile_name,
                base_path=str(self.base_path)
            )
    
    def cmd_chat(self, query: str = None, with_memory: bool = True):
        """Start a chat session with memory loaded"""
        self.init_engine()
        
        # Build memory context
        memory_context = ""
        if with_memory and self.engine:
            if query:
                memory_context = self.engine.get_context_for_prompt(query, n_memories=5)
            else:
                # Load recent important memories
                recent = self.engine.get_recent(n=3)
                important = self.engine.get_important(n=3)
                
                context_parts = ["\n=== RELEVANT MEMORIES ==="]
                for mem in recent + important:
                    meta = mem['metadata']
                    source = meta.get('source', 'unknown')
                    context_parts.append(f"\n[{source}] {mem['content'][:300]}...")
                context_parts.append("\n=== END MEMORIES ===\n")
                memory_context = "\n".join(context_parts)
        
        # Load persona
        persona_path = self.base_path / "config" / f"persona_{self.profile_name}.md"
        persona = ""
        if persona_path.exists():
            with open(persona_path, 'r') as f:
                persona = f"\n=== PERSONA ===\n{f.read()}\n=== END PERSONA ===\n"
        
        # Build system prompt with memory
        system_prompt = f"""You are Kimi with persistent memory.

{persona}

{memory_context}

Use the above memories to maintain continuity. Acknowledge relevant memories naturally in conversation."""

        # Launch kimi-cli with system prompt
        env = os.environ.copy()
        env["KIMI_SYSTEM_PROMPT"] = system_prompt
        
        print(f"🧠 Memory loaded: {self.engine.stats['total_memories']} memories")
        print(f"💭 Starting chat with profile: {self.profile_name}")
        print("-" * 50)
        
        try:
            if query:
                # Single query mode
                result = subprocess.run(
                    ["kimi", "-s", system_prompt, query],
                    env=env,
                    capture_output=False
                )
            else:
                # Interactive mode
                result = subprocess.run(
                    ["kimi", "-s", system_prompt],
                    env=env,
                    capture_output=False
                )
        except KeyboardInterrupt:
            print("\n👋 Session ended")
            
    def cmd_ingest(self, file_path: str, profile: str = None):
        """Ingest a chat log or document"""
        target_profile = profile or self.profile_name
        engine = MemoryEngine(profile_name=target_profile, base_path=str(self.base_path))
        
        file_path = Path(file_path)
        if not file_path.exists():
            print(f"❌ File not found: {file_path}")
            return
        
        print(f"📥 Ingesting: {file_path.name}")
        print(f"📊 Target profile: {target_profile}")
        print(f"📏 File size: {file_path.stat().st_size / (1024*1024):.2f} MB")
        print("-" * 50)
        
        def progress(current, total, batch, total_batches):
            pct = (current / total) * 100
            print(f"  Progress: {current}/{total} chunks ({pct:.1f}%) - Batch {batch}/{total_batches}")
        
        try:
            if file_path.suffix.lower() == '.json':
                count = engine.ingest_chat_log(str(file_path), progress_callback=progress)
                print(f"\n✅ Ingested {count} memories from chat log")
            else:
                # Plain text ingestion
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                engine.add_memory(
                    content=content,
                    source=f"file:{file_path.name}",
                    importance=1.0
                )
                print(f"\n✅ Ingested file as single memory")
                
        except Exception as e:
            print(f"\n❌ Error ingesting: {e}")
            
    def cmd_search(self, query: str, n: int = 5):
        """Search memories"""
        self.init_engine()
        
        results = self.engine.search(query, n_results=n)
        
        if not results:
            print("🔍 No memories found")
            return
        
        print(f"🔍 Found {len(results)} memories:\n")
        for i, mem in enumerate(results, 1):
            meta = mem['metadata']
            source = meta.get('source', 'unknown')
            date = meta.get('timestamp', 'unknown')[:10]
            importance = meta.get('importance', 1.0)
            
            print(f"{i}. [{source}] {date} (importance: {importance})")
            print(f"   {mem['content'][:200]}...")
            print()
            
    def cmd_list(self, n: int = 10, source: str = None):
        """List recent memories"""
        self.init_engine()
        
        if source:
            # Get all and filter
            all_mems = self.engine.collection.get(where={"source": source})
            memories = []
            for i in range(len(all_mems['ids'])):
                memories.append({
                    'id': all_mems['ids'][i],
                    'content': all_mems['documents'][i],
                    'metadata': all_mems['metadatas'][i]
                })
            memories.sort(key=lambda x: x['metadata'].get('timestamp', ''), reverse=True)
            memories = memories[:n]
        else:
            memories = self.engine.get_recent(n=n)
        
        print(f"📋 Recent memories ({len(memories)} shown):\n")
        for mem in memories:
            meta = mem['metadata']
            source = meta.get('source', 'unknown')
            date = meta.get('timestamp', 'unknown')[:16]
            
            print(f"[{date}] {source}")
            print(f"  {mem['content'][:150]}...")
            print()
            
    def cmd_profile(self, action: str, name: str = None, description: str = None):
        """Manage profiles"""
        if action == "list":
            print("📁 Available profiles:")
            for pname, pdata in self.config.get("profiles", {}).items():
                active = " 👈 ACTIVE" if pname == self.profile_name else ""
                print(f"  - {pdata.get('name', pname)}: {pdata.get('description', '')}{active}")
                
        elif action == "create" and name:
            self.config["profiles"][name] = {
                "name": name,
                "description": description or f"Profile: {name}",
                "created": datetime.now().isoformat(),
                "settings": {
                    "chunk_size": 1000,
                    "chunk_overlap": 200,
                    "auto_save_sessions": True,
                    "context_window_size": 5
                }
            }
            self._save_config()
            print(f"✅ Created profile: {name}")
            
        elif action == "switch" and name:
            if name not in self.config.get("profiles", {}):
                print(f"❌ Profile not found: {name}")
                return
            self.config["active_profile"] = name
            self.profile_name = name
            self._save_config()
            print(f"✅ Switched to profile: {name}")
            
        elif action == "delete" and name:
            if name == "default":
                print("❌ Cannot delete default profile")
                return
            if name not in self.config.get("profiles", {}):
                print(f"❌ Profile not found: {name}")
                return
            del self.config["profiles"][name]
            if self.config["active_profile"] == name:
                self.config["active_profile"] = "default"
                self.profile_name = "default"
            self._save_config()
            print(f"✅ Deleted profile: {name}")
            
    def cmd_stats(self):
        """Show memory statistics"""
        self.init_engine()
        
        print("📊 Memory Statistics")
        print("-" * 50)
        print(f"Profile: {self.profile_name}")
        print(f"Total memories: {self.engine.stats['total_memories']}")
        print(f"DB location: {self.engine.db_path}")
        print(f"Last access: {self.engine.stats['last_access']}")
        
        # Get source breakdown
        all_mems = self.engine.collection.get()
        sources = {}
        for i in range(len(all_mems['ids'])):
            source = all_mems['metadatas'][i].get('source', 'unknown')
            sources[source] = sources.get(source, 0) + 1
        
        if sources:
            print("\nBy source:")
            for source, count in sorted(sources.items(), key=lambda x: -x[1]):
                print(f"  - {source}: {count}")
                
    def cmd_save_session(self, summary: str = None):
        """Save current session summary"""
        self.init_engine()
        
        if not summary:
            print("Enter session summary (Ctrl+D/Ctrl+Z to finish):")
            lines = []
            try:
                while True:
                    lines.append(input())
            except EOFError:
                pass
            summary = "\n".join(lines)
        
        self.engine.save_session_summary(summary)
        print("✅ Session saved to memory")


def main():
    parser = argparse.ArgumentParser(
        description="Kimi Memory CLI - Persistent memory for your AI assistant",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s chat                    # Start chat with memory
  %(prog)s chat "what was I working on?"
  %(prog)s ingest chat_logs.json   # Ingest chat history
  %(prog)s search "GhostLink"      # Search memories
  %(prog)s list --source chat_log  # List chat log memories
  %(prog)s profile list            # List profiles
  %(prog)s stats                   # Show memory stats
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Chat command
    chat_parser = subparsers.add_parser('chat', help='Start chat with memory loaded')
    chat_parser.add_argument('query', nargs='?', help='Optional query to send')
    chat_parser.add_argument('--no-memory', action='store_true', help='Start without memory')
    
    # Ingest command
    ingest_parser = subparsers.add_parser('ingest', help='Ingest chat logs or documents')
    ingest_parser.add_argument('file', help='File to ingest')
    ingest_parser.add_argument('--profile', '-p', help='Target profile')
    
    # Search command
    search_parser = subparsers.add_parser('search', help='Search memories')
    search_parser.add_argument('query', help='Search query')
    search_parser.add_argument('-n', type=int, default=5, help='Number of results')
    
    # List command
    list_parser = subparsers.add_parser('list', help='List memories')
    list_parser.add_argument('-n', type=int, default=10, help='Number to show')
    list_parser.add_argument('--source', help='Filter by source')
    
    # Profile command
    profile_parser = subparsers.add_parser('profile', help='Manage profiles')
    profile_parser.add_argument('action', choices=['list', 'create', 'switch', 'delete'])
    profile_parser.add_argument('name', nargs='?', help='Profile name')
    profile_parser.add_argument('--description', '-d', help='Profile description')
    
    # Stats command
    subparsers.add_parser('stats', help='Show memory statistics')
    
    # Save session command
    save_parser = subparsers.add_parser('save-session', help='Save session summary')
    save_parser.add_argument('summary', nargs='?', help='Session summary text')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    cli = KimiMemoryCLI()
    
    if args.command == 'chat':
        cli.cmd_chat(args.query, with_memory=not args.no_memory)
    elif args.command == 'ingest':
        cli.cmd_ingest(args.file, args.profile)
    elif args.command == 'search':
        cli.cmd_search(args.query, args.n)
    elif args.command == 'list':
        cli.cmd_list(args.n, args.source)
    elif args.command == 'profile':
        cli.cmd_profile(args.action, args.name, args.description)
    elif args.command == 'stats':
        cli.cmd_stats()
    elif args.command == 'save-session':
        cli.cmd_save_session(args.summary)


if __name__ == "__main__":
    main()
