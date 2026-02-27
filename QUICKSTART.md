# Quick Start - Kimi Memory System

## For Your 350MB+ Chat Logs

### Step 1: Setup (One-time)
```bash
cd kimi-memory
pip install -r requirements.txt
```

### Step 2: Ingest Your Chat History
```bash
# Profile 1 (GPT 1-2.5 years)
.\kimi-mem ingest "C:\path\to\profile1_chat.json"

# Profile 2 (GPT 3-5.2 years)  
.\kimi-mem ingest "C:\path\to\profile2_chat.json"
```

**Note:** First run downloads 79MB embedding model (one-time).

The chunker will:
- Split 350MB files into 1000-token chunks
- Show progress during ingestion
- Handle both old and new OpenAI formats

### Step 3: Chat with Memory
```bash
.\kimi-mem chat
```

Your memories auto-load into context. Try asking:
- "What projects have I worked on?"
- "What did we discuss about GhostLink?"
- "What coding patterns do I prefer?"

### Step 4: Manage Memories

```bash
# Search specific topics
.\kimi-mem search "Rust project"

# List recent memories
.\kimi-mem list

# View stats
.\kimi-mem stats

# Save session summary
.\kimi-mem save-session "Fixed GhostLink audio sync bug today"
```

## Using Multiple Profiles

Create separate profiles for different contexts:

```bash
# Create work profile
.\kimi-mem profile create work --description "Work projects"

# Ingest work chats
.\kimi-mem ingest "work_chats.json" --profile work

# Switch to work mode
.\kimi-mem profile switch work
.\kimi-mem chat
```

## Memory System Architecture

```
Your Chat Logs (350MB+ JSON)
        |
        v
[Memory Chunker] → 1000-token chunks + 200 overlap
        |
        v
[ChromaDB] → all-MiniLM-L6-v2 embeddings
        |
        v
[Vector Search] → Top-K relevant memories
        |
        v
[Context Window] → Injected into Kimi prompt
```

## File Locations

- **Memories:** `kimi-memory/profiles/<profile>/chroma_db/`
- **Config:** `kimi-memory/config/profiles.json`
- **Persona:** `kimi-memory/config/persona_*.md`

## Troubleshooting

**Out of Memory during ingest?**
The chunker processes in batches. 350MB files work fine, just takes time.

**Want to start fresh?**
Delete `profiles/` folder (⚠️ loses all memories).

**Unicode errors on Windows?**
Use PowerShell 7+ or set: `[Console]::OutputEncoding = [System.Text.Encoding]::UTF8`

## Next Steps

1. Ingest both your 350MB profiles
2. Create custom personas for each
3. Use `save-session` at end of each chat
4. Watch your AI remember everything!

---

**Pro tip:** After ingesting your 5+ years of chat history, the system will know you better than anyone. Ask it to summarize your evolution as a developer! 🚀
