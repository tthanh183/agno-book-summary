# Tech Book Summarizer with Agno 📚🤖

> A comprehensive demonstration of **Agno's powerful features** - building an intelligent agent that summarizes technical books using Session Management, Memory, Custom Tools, Storage, and Knowledge Base (RAG).

## 🌟 What is Agno?

[Agno](https://github.com/agno-agi/agno) is a modern Python framework for building AI agents with production-ready features like memory, storage, knowledge bases, and tool calling - all with minimal code.

## 🎯 Why This Project?

This project showcases **ALL major Agno features** in a real-world application:

✅ **Session Management** - Continue conversations across multiple runs  
✅ **Agent Memory** - Agent remembers previous interactions and builds context  
✅ **Custom Tools/Functions** - Extend agent capabilities with custom Python functions  
✅ **Storage (SQLite)** - Persistent storage for agent data and metadata  
✅ **Knowledge Base (RAG)** - Vector-based retrieval for book content  
✅ **Tool Calling** - Agent autonomously uses tools to analyze books

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                   BookSummarizerAgent                        │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  📝 Session Management                                        │
│  ├─ Tracks conversation across runs                          │
│  └─ session_id for continuity                                │
│                                                               │
│  🧠 Memory (AgentMemory)                                      │
│  ├─ Creates user memories                                    │
│  ├─ Generates session summaries                              │
│  └─ Updates after each run                                   │
│                                                               │
│  🔧 Custom Tools                                              │
│  ├─ extract_quotes()                                          │
│  ├─ count_words()                                             │
│  ├─ extract_chapter_titles()                                 │
│  ├─ analyze_book_structure()                                 │
│  └─ search_keywords()                                         │
│                                                               │
│  💾 Storage (SqliteAgentStorage)                              │
│  ├─ Persists agent data                                      │
│  ├─ Stores session information                               │
│  └─ Maintains run history                                    │
│                                                               │
│  📚 Knowledge Base (TextKnowledgeBase)                        │
│  ├─ Vector storage for book content                          │
│  ├─ RAG for intelligent retrieval                            │
│  └─ Search capabilities                                      │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

## 📦 Project Structure

```
agno/
├── agent.py              # Main agent with all Agno features
├── tools.py              # Custom tool functions
├── utils.py              # Helper utilities
├── demo.py               # Feature demonstration script
├── requirements.txt      # Dependencies
├── .env.example          # Environment template
├── example_book.md       # Sample book content
├── COMPARISON.md         # Before/After comparison
│
├── storage/              # Auto-created by Agno
│   └── agent_storage.db  # SQLite database
│
├── knowledge/            # Auto-created by Agno
│   └── [vector store]    # ChromaDB vector storage
│
└── summaries/            # Generated summaries
    └── *.md
```

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or create the project
cd agno

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure API Key

```bash
# Copy environment template
cp .env.example .env

# Edit .env and add your OpenAI API key
OPENAI_API_KEY=your_key_here
```

**💰 Cost Optimization:**

- Default uses `gpt-4o-mini` (~$0.15 per 1M input tokens) - **90% cheaper than GPT-4o**
- A 100-page PDF costs ~$0.10-0.30 to summarize
- To use GPT-4o instead: `BookSummarizerAgent(model_name="gpt-4o")`

### 3. Run the Agent

**Option A: Quick Test (with any book file)**

```bash
# Use your own book file (TXT, MD, or PDF)
python agent.py path/to/your/book.pdf

# Or if you have example_book.md
python agent.py
```

**Option B: Full Interactive Demo**

```bash
# Run complete demo with your book
python demo.py path/to/your/book.pdf

# Or use example_book.md if available
python demo.py
```

**Supported file formats:** `.txt`, `.md`, `.pdf` - works with long books (100+ pages)!

You'll see the agent:

- ✅ Use 5 custom tools automatically
- ✅ Maintain memory across conversations
- ✅ Store data in SQLite
- ✅ Add books to knowledge base (RAG)
- ✅ Generate comprehensive summaries

## 🎓 Agno Features Deep Dive

### 1. Session & Memory 🧠

```python
from agno.memory.agent import AgentMemory

# Initialize Memory
memory = AgentMemory(
    create_user_memories=True,          # Build user profile
    create_session_summary=True,        # Summarize sessions
    update_user_memories_after_run=True # Auto-update
)

# Agent remembers across runs
agent = Agent(
    memory=memory,
    add_history_to_messages=True,  # Include history in context
    num_history_runs=5             # Last 5 interactions
)

# Continue previous session
response = agent.run(
    message="What did we discuss last time?",
    session_id="session_20260111"  # Same session ID
)
```

**Benefits:**

- Agent maintains context across multiple runs
- Builds understanding of user preferences
- Creates coherent multi-turn conversations
- Session summaries for quick context loading

### 2. Custom Tools/Functions 🔧

```python
from agno import Agent

def analyze_book_structure(text: str) -> dict:
    """Custom tool for book analysis"""
    stats = count_words(text)
    chapters = extract_chapter_titles(text)
    return {
        "statistics": stats,
        "chapter_count": len(chapters),
        "chapters": chapters
    }

# Register tools with agent
agent = Agent(
    tools=[
        extract_quotes,
        count_words,
        analyze_book_structure,
        search_keywords
    ],
    show_tool_calls=True  # Show when tools are used
)

# Agent automatically decides when to use tools
response = agent.run("Analyze this book and summarize it")
# Agent will call analyze_book_structure, extract_quotes, etc.
```

**Benefits:**

- Extend agent capabilities with Python functions
- Agent autonomously decides which tools to use
- Type-safe with automatic schema generation
- Can combine multiple tools intelligently

### 3. Storage (SQLite) 💾

```python
from agno.storage.agent.sqlite import SqliteAgentStorage

# Initialize Storage
storage = SqliteAgentStorage(
    table_name="book_summaries",
    db_file="storage/agent_storage.db"
)

# Agent automatically stores data
agent = Agent(
    storage=storage,
    # All runs, sessions, and memories are persisted
)

# Query storage
all_sessions = storage.get_all_sessions()
session_data = storage.get_session(session_id="session_123")
```

**Benefits:**

- Automatic persistence of all agent data
- SQLite for reliability and portability
- Query capabilities for analytics
- No manual database management needed

### 4. Knowledge Base (RAG) 📚

```python
from agno.knowledge.text import TextKnowledgeBase

# Initialize Knowledge Base
knowledge = TextKnowledgeBase(
    path="knowledge",      # Storage directory
    num_documents=5        # Top-K retrieval
)

# Add content
knowledge.load_text(
    text=book_content,
    id="book_pragmatic_programmer",
    name="The Pragmatic Programmer"
)

# Agent automatically uses knowledge
agent = Agent(
    knowledge_base=knowledge,
    # Agent can now reference book content
)

# Search manually
results = knowledge.search(query="design patterns", limit=3)
```

**Benefits:**

- RAG (Retrieval Augmented Generation) out of the box
- Vector-based semantic search
- Handles large documents efficiently
- Automatic chunking and embedding

### 5. Complete Integration 🎯

Here's how they all work together:

```python
from agno import Agent
from agno.models.openai import OpenAIChat
from agno.storage.agent.sqlite import SqliteAgentStorage
from agno.memory.agent import AgentMemory
from agno.knowledge.text import TextKnowledgeBase

# Create agent with ALL features
agent = Agent(
    model=OpenAIChat(id="gpt-4o"),

    # Memory for context
    memory=AgentMemory(
        create_user_memories=True,
        create_session_summary=True
    ),

    # Storage for persistence
    storage=SqliteAgentStorage(
        table_name="summaries",
        db_file="storage/db.sqlite"
    ),

    # Knowledge base for RAG
    knowledge_base=TextKnowledgeBase(
        path="knowledge",
        num_documents=5
    ),

    # Custom tools
    tools=[analyze_book, extract_quotes, search_text],

    # History tracking
    add_history_to_messages=True,
    num_history_runs=5
)

# Run with session
response = agent.run(
    message="Summarize this technical book",
    session_id="session_001"
)

# Everything is automatically:
# ✅ Stored in SQLite
# ✅ Remembered in memory
# ✅ Indexed in knowledge base
# ✅ Available for tool usage
```

## 💻 Usage Examples

### Basic Summarization

```python
from agent import BookSummarizerAgent

# Create agent
agent = BookSummarizerAgent()

# Summarize a book
summary_path = agent.summarize_book(
    book_path="my_tech_book.md",
    add_to_knowledge=True  # Add to knowledge base
)
```

### Chat with Memory

```python
# First interaction
agent.chat("What are the key principles in the book?")

# Later interaction (remembers context)
agent.chat("Can you explain the first principle in more detail?")
# Agent remembers which book and which principle!
```

### Continue Previous Session

```python
# Start new session
agent1 = BookSummarizerAgent(session_id="my_session")
agent1.summarize_book("book1.md")

# Later... continue the same session
agent2 = BookSummarizerAgent(session_id="my_session")
agent2.chat("What was the book about?")
# Agent has full context from previous run!
```

### Search Knowledge Base

```python
# Search across all added books
results = agent.search_knowledge(
    query="design patterns",
    num_results=5
)

for result in results:
    print(f"Found in: {result.name}")
    print(f"Content: {result.content[:200]}...")
```

### Custom Tools in Action

When you run the agent, it automatically uses tools:

```
🤖 Generating summary with Agno agent...
🔧 Agent will use tools to analyze the book deeply...

🔧 Tool Call: analyze_book_structure
   Input: {"text": "...book content..."}

🔧 Tool Call: extract_quotes
   Input: {"text": "...book content...", "max_quotes": 10}

🔧 Tool Call: extract_chapter_titles
   Input: {"text": "...book content..."}

✅ Analysis complete. Generating summary...
```

## 🎨 Output Format

The agent generates rich, structured summaries:

```markdown
# Book Title - Summary

## 📊 Book Analysis

- **Word Count:** 45,230 words
- **Reading Time:** ~3.4 hours
- **Chapters:** 12
- **Code Examples:** 45 snippets

## 📖 Overview

[Generated overview...]

## 🔑 Key Concepts

[Extracted key concepts...]

## 💡 Important Takeaways

[Actionable insights...]

## 💬 Notable Quotes

> "Quote extracted by extract_quotes tool"
> "Another insightful quote"

## 📚 Chapter Breakdown

1. Chapter 1: Introduction
2. Chapter 2: Core Concepts
   ...
```

## 🔍 Monitoring & Debugging

### View Storage

```bash
sqlite3 storage/agent_storage.db

# Query sessions
SELECT * FROM book_summaries_sessions;

# Query runs
SELECT * FROM book_summaries_runs;
```

### Check Knowledge Base

```python
# List all documents
docs = agent.knowledge_base.get_all()
print(f"Documents in KB: {len(docs)}")

# Search
results = agent.knowledge_base.search("pattern", limit=5)
```

### Session History

```python
# List all sessions
sessions = agent.list_storage_sessions()
print("All sessions:", sessions)

# Get memory info
memory_info = agent.get_session_memory()
print(memory_info)
```

## 🎯 Real-World Benefits

### Compared to Basic LLM Calls

| Feature              | Basic LLM                | With Agno                     |
| -------------------- | ------------------------ | ----------------------------- |
| Conversation Context | ❌ Lost between calls    | ✅ Maintained automatically   |
| Tool Usage           | ❌ Manual implementation | ✅ Automatic function calling |
| Data Persistence     | ❌ DIY database code     | ✅ Built-in SQLite storage    |
| Long Documents       | ❌ Context window limits | ✅ RAG with knowledge base    |
| Memory               | ❌ Stateless             | ✅ User & session memories    |
| Code Complexity      | 🔴 High                  | 🟢 Low                        |

### Production Ready

- **Persistent Storage:** SQLite for reliability
- **Scalable:** ChromaDB for vector operations
- **Maintainable:** Clean abstractions
- **Observable:** Built-in logging and tool call visibility
- **Extensible:** Easy to add new tools and capabilities

## 🛠️ Customization

### Add Your Own Tools

```python
def extract_code_examples(text: str) -> list[dict]:
    """Extract code snippets from markdown"""
    # Your implementation
    return code_snippets

# Add to agent
agent.agent.tools.append(extract_code_examples)
```

### Use Different Models

```python
# Anthropic Claude
from agno.models.anthropic import AnthropicChat

agent = BookSummarizerAgent(
    model=AnthropicChat(id="claude-3-5-sonnet-20241022")
)

# Azure OpenAI
from agno.models.azure import AzureOpenAIChat

agent = BookSummarizerAgent(
    model=AzureOpenAIChat(...)
)
```

### Custom Storage

```python
# PostgreSQL
from agno.storage.agent.postgres import PostgresAgentStorage

storage = PostgresAgentStorage(
    table_name="summaries",
    db_url="postgresql://..."
)
```

## 📈 Performance Tips

1. **Chunk Large Books:** Handled automatically by `chunk_text()`
2. **Limit History:** Set `num_history_runs` appropriately
3. **Knowledge Base Size:** Monitor vector store size
4. **Tool Complexity:** Keep tools focused and fast
5. **Session Management:** Archive old sessions periodically

## 🤝 Contributing

Ideas for enhancements:

- [ ] PDF support
- [ ] Batch processing
- [ ] Comparison summaries (compare multiple books)
- [ ] Export to different formats (PDF, HTML)
- [ ] Web interface
- [ ] Streaming responses
- [ ] Multi-language support

## 📚 Learn More

- **Agno Documentation:** [https://docs.agno.ai](https://docs.agno.ai)
- **Agno GitHub:** [https://github.com/agno-agi/agno](https://github.com/agno-agi/agno)
- **Examples:** [https://github.com/agno-agi/agno/tree/main/examples](https://github.com/agno-agi/agno/tree/main/examples)

## � Project Structure

### Core Files (10 files)

**Code Files:**

- `agent.py` - Main agent with all Agno features (Session, Memory, Tools, Storage, Knowledge)
- `tools.py` - 5 custom tools for book analysis
- `utils.py` - Helper functions for file I/O and text processing

**Demo & Documentation:**

- `demo.py` - Simple demo showcasing all features
- `README.md` - This file - complete documentation
- `COMPARISON.md` - Before/After comparison showing Agno's value
- `example_book.md` - Sample book for testing (optional)

**Configuration:**

- `requirements.txt` - Python dependencies
- `.env.example` - Environment variable template
- `.gitignore` - Git ignore rules

### Auto-Generated Directories

Created automatically when you run the agent:

```
storage/              # Agno Storage (SQLite)
├── agent_storage.db  # All sessions, runs, memories

tmp/lancedb/          # Agno Knowledge Base (LanceDB)
├── book_knowledge.lance/  # Vector database

summaries/            # Your generated summaries
└── *.md              # Markdown summaries
```

## �📄 License

MIT License - Feel free to use in your projects!

---

## 🎉 Conclusion

This project demonstrates how **Agno makes building production-ready AI agents simple**:

- ✅ **5 lines** to add memory vs. 100+ lines manually
- ✅ **10 lines** for storage vs. full database implementation
- ✅ **3 lines** for RAG vs. vector database setup
- ✅ **Functions as tools** - no schema writing needed

**Agno handles the complexity so you can focus on your agent's logic! 🚀**

---

**Built with ❤️ using [Agno](https://github.com/agno-agi/agno)**
