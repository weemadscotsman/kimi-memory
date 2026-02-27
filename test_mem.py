import sys
sys.path.insert(0, 'core')
from memory_engine import MemoryEngine

print("Creating engine...")
engine = MemoryEngine('test')
print(f"Engine ready. Memories: {engine.stats['total_memories']}")

print("Adding test memory...")
mid = engine.add_memory('Test memory content', source='test')
print(f"Added: {mid}")

print("Searching...")
results = engine.search('test')
print(f"Found {len(results)} results")

for r in results[:2]:
    print(f"  - {r['content'][:50]}...")

print("TEST PASSED")
