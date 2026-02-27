# 🧠 Kimi Memory System

**Persistent memory for Kimi CLI** - Never lose context again. Your AI assistant that remembers everything across sessions.

## 🚀 Quick Start

### 1. Install Dependencies
```bash
cd kimi-memory
pip install -r requirements.txt
```

### 2. Start Chatting with Memory
```bash
# Windows
.\kimi-mem.bat chat

# Or use PowerShell
.\kimi-mem.ps1 chat
```

### 3. Ingest Your Chat History
```bash
# Ingest your 350MB+ OpenAI chat logs
.\kimi-mem ingest "path/to/chat_logs.json"
```

## 📂 Project Structure

```
kimi-memory/
├── core/                   # Memory engine
│   ├── memory_engine.py   # Core vector DB logic
│   └── __init__.py
├── config/                # Configuration
│   ├── profiles.json      # Profile settings
│   └── persona_*.md       # AI personas
├── profiles/              # Profile data (ChromaDB)
│   └── default/           # Default profile DB
├── scripts/               # CLI scripts
│   └── kimi-mem.py        # Main CLI wrapper
├── logs/                  # Session logs
├── kimi-mem.bat          # Windows launcher
├── kimi-mem.ps1          # PowerShell launcher
└── README.md
```

## 🎮 Commands

### Chat with Memory
```bash
# Interactive mode with memory loaded
.\kimi-mem chat

# Single query
.\kimi-mem chat "what was I working on last time?"

# Start fresh (no memory)
.\kimi-mem chat --no-memory
```

### Ingest Data
```bash
# Ingest OpenAI chat export
.\kimi-mem ingest "conversations.json"

# Ingest to specific profile
.\kimi-mem ingest "data.json" --profile work

# Ingest any text file
.\kimi-mem ingest "notes.txt"
```

### Search Memories
```bash
# Semantic search
.\kimi-mem search "GhostLink project"

# More results
.\kimi-mem search "code" -n 10
```

### List Memories
```bash
# Recent memories
.\kimi-mem list

# Filter by source
.\kimi-mem list --source chat_log

# Show more
.\kimi-mem list -n 20
```

### Profile Management
```bash
# List profiles
.\kimi-mem profile list

# Create new profile
.\kimi-mem profile create work --description "Work related memories"

# Switch profile
.\kimi-mem profile switch work

# Delete profile
.\kimi-mem profile delete work
```

### Statistics
```bash
.\kimi-mem stats
```

## 🧬 Memory Architecture

### Chunking Strategy
- **Chunk Size**: 1000 tokens (configurable)
- **Overlap**: 200 tokens for context continuity
- **Sources**: chat_log, conversation, file, user_defined, session_summary

### Vector Database
- **Backend**: ChromaDB
- **Embedding**: Default ChromaDB embeddings (configurable)
- **Distance**: Cosine similarity
- **Storage**: Local persistent

### Importance Scoring
- `1.0` - Default
- `1.2` - Chat logs
- `1.5` - Session summaries, user-defined important memories
- `2.0` - Critical information

## 📥 Supported Formats

### OpenAI Chat Export
The system handles both old and new OpenAI export formats:
```json
[
  {
    "title": "Conversation Title",
    "create_time": 1234567890,
    "messages": [
      {"role": "user", "content": "Hello"},
      {"role": "assistant", "content": "Hi there!"}
    ]
  }
]
```

### Newer Mapping Format
Also supports the newer `mapping` format with node-based conversations.

### Plain Text
Any `.txt` file is ingested as a single memory entry.

## 🎭 Profiles

Profiles allow you to maintain separate memory contexts:

- **default** - General purpose
- **work** - Work projects, code, professional
- **personal** - Personal conversations, life stuff
- **project_X** - Specific project memories

Each profile has its own ChromaDB instance and can have custom personas.

## ⚙️ Configuration

Edit `config/profiles.json`:

```json
{
  "active_profile": "default",
  "profiles": {
    "default": {
      "settings": {
        "chunk_size": 1000,
        "chunk_overlap": 200,
        "auto_save_sessions": true,
        "context_window_size": 5
      }
    }
  }
}
```

## 🔧 Advanced Usage

### Custom Persona
Create `config/persona_work.md`:
```markdown
# Kimi Memory Persona: Work

## Identity
You are a coding assistant specializing in Rust and systems programming.

## Key Memories
- User is building GhostLink Pro (remote desktop)
- User prefers concise, technical responses
- User values code examples
```

### Batch Ingestion
For multiple files:
```powershell
Get-ChildItem *.json | ForEach-Object { \kimi-mem ingest $_.FullName }
```

### Memory in Scripts
```python
from core.memory_engine import MemoryEngine

engine = MemoryEngine("default")
engine.add_memory("Important note", importance=2.0)
results = engine.search("note")
```

## 📝 Session Persistence

At the end of each session, save a summary:
```bash
.\kimi-mem save-session
# Or provide directly
.\kimi-mem save-session "Worked on GhostLink audio sync today"
```

This gets stored with high importance for future recall.

## 🔒 Privacy

- All data stored **locally** in `profiles/`
- No cloud uploads
- ChromaDB runs embedded
- You own your data completely

## 🐛 Troubleshooting

### Import Error
```bash
pip install -r requirements.txt
```

### Large Files (350MB+)
The chunking system handles this automatically. Progress is shown during ingestion.

### Memory Not Loading
Check: `.\kimi-mem stats`

### Reset Everything
Delete `profiles/` directory (⚠️ loses all memories).

## 🎯 Future Enhancements

- [ ] Web UI for memory browsing
- [ ] Memory editing/deletion UI
- [ ] Auto-session summarization
- [ ] Memory consolidation (merge similar)
- [ ] Export memories to various formats
- [ ] Multi-modal memory (images, audio)

---

**Built with ❤️ for persistent AI context**
