"""
Simple Demo - Showcase Agno Features
Run this to see all Agno features in action

Usage:
    python demo.py                    # Uses example_book.md if exists
    python demo.py path/to/book.txt   # Uses your custom book
"""

import sys
from agent import BookSummarizerAgent
from pathlib import Path


def main():
    """Run simplified demo"""
    print("\n" + "🌟"*30)
    print("   AGNO BOOK SUMMARIZER - Feature Demo")
    print("🌟"*30)

    # Get book path from command line or use default
    if len(sys.argv) > 1:
        book_path = sys.argv[1]
    else:
        book_path = "example_book.md"

    if not Path(book_path).exists():
        print(f"\n⚠️  Book file '{book_path}' not found!")
        print("\nUsage:")
        print("  python demo.py                    # Uses example_book.md")
        print("  python demo.py path/to/book.txt   # Uses your book")
        print("\nPlease provide a valid book file (txt, md, or any text file)")
        return

    print(f"\n📖 Using book: {book_path}")
    print("\n📚 This demo showcases Agno's key features:")
    print("  ✅ Custom Tools (5 functions)")
    print("  ✅ Memory (conversation context)")
    print("  ✅ Knowledge Base (RAG)")
    print("  ✅ Storage (SQLite)")
    print("  ✅ Session Management")

    # Demo 1: Summarize with tools
    print("\n" + "="*60)
    print("🎯 Demo 1: Book Summarization with Tools")
    print("="*60)

    agent = BookSummarizerAgent(session_id="demo_session")

    print("\n📖 Summarizing book...")
    print("Watch the agent use tools automatically!\n")

    summary_path = agent.summarize_book(book_path, add_to_knowledge=True)
    print(f"\n✅ Done! Summary: {summary_path}")

    # Demo 2: Chat with memory
    print("\n" + "="*60)
    print("🎯 Demo 2: Chat with Memory")
    print("="*60)
    print("\n💬 Agent remembers the book we just summarized...\n")

    agent.chat("What were the top 3 key concepts from the book?")

    # Demo 3: Knowledge search
    print("\n" + "="*60)
    print("🎯 Demo 3: Knowledge Base Search")
    print("="*60)
    print("\n🔍 Searching the knowledge base...\n")

    results = agent.search_knowledge("software principles", num_results=2)

    # Demo 4: Session info
    print("\n" + "="*60)
    print("🎯 Demo 4: Session & Storage")
    print("="*60)

    sessions = agent.list_storage_sessions()
    print(f"\n📦 Sessions in storage: {len(sessions)}")
    print(f"💾 Storage: storage/agent_storage.db")
    print(f"🧠 Memory: Enabled")
    print(f"📚 Knowledge: tmp/lancedb/")

    print("\n" + "="*60)
    print("🎉 Demo Complete!")
    print("="*60)
    print("""
✅ Tools - Agent used analyze_book_structure, extract_quotes, etc.
✅ Memory - Agent maintained conversation context
✅ Knowledge Base - RAG-powered semantic search
✅ Storage - All data persisted to SQLite
✅ Sessions - Conversations can continue later

📁 Check out:
  • Summary: summaries/
  • Storage: storage/agent_storage.db
  • Knowledge: tmp/lancedb/
  • Docs: README.md & COMPARISON.md
    """)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Demo interrupted. Goodbye!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nMake sure you have:")
        print("  1. pip install -r requirements.txt")
        print("  2. .env with OPENAI_API_KEY")
        print("  3. A book file (txt, md, etc.)")
        print("\nUsage: python demo.py [path/to/book.txt]")
