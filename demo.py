#!/usr/bin/env python3
"""
Quick demo of Kimi Memory System
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "core"))

from memory_engine import MemoryEngine, MemoryEntry

def demo():
    print("[BRAIN] Kimi Memory System Demo")
    print("=" * 50)
    
    # Initialize
    print("\n1. Initializing memory engine...")
    engine = MemoryEngine("demo")
    print(f"   [OK] Engine ready. Current memories: {engine.stats['total_memories']}")
    
    # Add some demo memories
    print("\n2. Adding demo memories...")
    
    memories = [
        ("User is building GhostLink Pro, a remote desktop platform in Rust with sub-5ms latency", 
         "project", 1.8),
        ("User prefers casual communication style with technical depth when needed",
         "preference", 1.5),
        ("GhostLink features: hardware encoding, WebRTC P2P, <5ms latency, 4MB binary",
         "project", 1.6),
        ("User has 2x 350MB+ chat log files from OpenAI dating back to GPT-1 through GPT-5.2",
         "fact", 1.4),
        ("User is working on Windows desktop environment with Python 3.12",
         "environment", 1.2),
        ("User values persistent memory and wants AI to remember across sessions",
         "preference", 1.7),
    ]
    
    for content, source, importance in memories:
        mid = engine.add_memory(content, source=source, importance=importance)
        print(f"   [OK] Added: {content[:50]}...")
    
    print(f"\n   Total memories now: {engine.stats['total_memories']}")
    
    # Search
    print("\n3. Testing semantic search...")
    query = "What is GhostLink?"
    print(f"   Query: '{query}'")
    results = engine.search(query, n_results=3)
    
    print(f"\n   Found {len(results)} relevant memories:")
    for i, mem in enumerate(results, 1):
        print(f"   {i}. [{mem['metadata']['source']}] {mem['content'][:60]}...")
    
    # Get recent
    print("\n4. Recent memories:")
    recent = engine.get_recent(n=3)
    for i, mem in enumerate(recent, 1):
        print(f"   {i}. {mem['content'][:60]}...")
    
    # Get important
    print("\n5. Important memories:")
    important = engine.get_important(min_importance=1.5, n=3)
    for i, mem in enumerate(important, 1):
        imp = mem['metadata'].get('importance', 1.0)
        print(f"   {i}. [importance: {imp}] {mem['content'][:50]}...")
    
    # Get context for prompt
    print("\n6. Building context for LLM prompt...")
    context = engine.get_context_for_prompt("Tell me about my projects", n_memories=4)
    print(context)
    
    # Stats
    print("\n7. Statistics:")
    print(f"   Profile: demo")
    print(f"   Total memories: {engine.stats['total_memories']}")
    print(f"   DB path: {engine.db_path}")
    
    print("\n" + "=" * 50)
    print("✅ Demo complete! Memory system is working.")
    print("\nNext: Run 'kimi-mem.py chat' to start chatting with memory")

if __name__ == "__main__":
    demo()
