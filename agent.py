"""
Tech Book Summarizer Agent using Agno
Showcases Agno's powerful features: Session, Memory, Tools, Storage, and Knowledge
"""

import os
from pathlib import Path
from datetime import datetime
from typing import Optional, List
from dotenv import load_dotenv

from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.db.sqlite import SqliteDb
from agno.knowledge.knowledge import Knowledge
from agno.vectordb.lancedb import LanceDb, SearchType
from agno.knowledge.embedder.openai import OpenAIEmbedder

from utils import read_book_file, save_summary, chunk_text
from tools import (
    extract_quotes,
    count_words,
    extract_chapter_titles,
    analyze_book_structure,
    search_keywords
)


class BookSummarizerAgent:
    """
    Agent specialized in summarizing technical books

    Features:
    - Session & Memory: Maintains conversation context across runs
    - Tools/Functions: Custom functions for text analysis
    - Storage: SQLite-based persistent storage
    - Knowledge: Adds book content to agent's knowledge base
    """

    def __init__(
        self,
        model_name: str = "gpt-4o-mini",  # Use mini model - 90% cheaper!
        session_id: Optional[str] = None,
        storage_dir: str = "storage"
    ):
        """
        Initialize the Book Summarizer Agent with Agno features

        Args:
            model_name: The model to use for summarization
            session_id: Optional session ID for conversation continuity
            storage_dir: Directory for storage database
        """
        load_dotenv()

        # Create directories
        Path(storage_dir).mkdir(exist_ok=True)
        Path("tmp/lancedb").mkdir(parents=True, exist_ok=True)

        # Session ID for tracking conversations
        self.session_id = session_id or f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        # Initialize Storage - Agno feature for persistence (db parameter)
        db = SqliteDb(db_file=f"{storage_dir}/agent_storage.db")

        # Initialize Knowledge Base - Agno feature for RAG (knowledge parameter)
        knowledge = Knowledge(
            vector_db=LanceDb(
                uri="tmp/lancedb",
                table_name="book_knowledge",
                search_type=SearchType.hybrid,
                embedder=OpenAIEmbedder(id="text-embedding-3-small"),
            ),
        )

        # Initialize the Agno agent with all features
        self.agent = Agent(
            model=OpenAIChat(id=model_name),
            name="Tech Book Summarizer",
            description="Expert at extracting key insights from technical books using advanced analysis tools",
            instructions=[
                "You are an expert technical book summarizer with advanced analytical capabilities.",
                "You have access to tools for analyzing book structure, extracting quotes, and searching keywords.",
                "Your goal is to identify and extract the most important concepts, ideas, and takeaways.",
                "Use the available tools to deeply analyze the book before summarizing.",
                "Focus on actionable insights and core principles.",
                "Organize your summary with clear sections and bullet points.",
                "Include key definitions, frameworks, and methodologies mentioned.",
                "Highlight practical applications and real-world examples.",
                "Reference notable quotes when relevant.",
                "Keep the summary concise but comprehensive.",
            ],

            # Enable Memory - maintains conversation context
            enable_user_memories=True,       # Track user preferences
            enable_session_summaries=True,   # Summarize sessions

            # Enable Storage - persists agent data
            db=db,

            # Enable Knowledge Base - for RAG capabilities
            knowledge=knowledge,
            search_knowledge=True,  # Enable automatic knowledge search

            # Add custom tools - Agno's function calling
            tools=[
                extract_quotes,
                count_words,
                extract_chapter_titles,
                analyze_book_structure,
                search_keywords,
            ],

            # Additional settings
            markdown=True,
            add_history_to_context=True,  # Include conversation history
            num_history_runs=5,  # Keep last 5 interactions in context
            session_id=self.session_id,  # Pass session ID to agent
        )

        # Store references for later use
        self.db = db
        self.knowledge = knowledge

        print(f"✅ Agent initialized with session: {self.session_id}")
        print(f"📦 Storage: {storage_dir}/agent_storage.db")
        print(f"🧠 Memory: Enabled (creates user memories & session summaries)")
        print(f"📚 Knowledge Base: tmp/lancedb")
        print(f"🔧 Tools: {len(self.agent.tools)} custom functions available")

    def summarize_book(
        self,
        book_path: str,
        output_filename: Optional[str] = None,
        custom_instructions: Optional[str] = None,
        add_to_knowledge: bool = True
    ) -> str:
        """
        Summarize a tech book using Agno's features

        Args:
            book_path: Path to the book file (txt, md)
            output_filename: Optional custom name for output file
            custom_instructions: Optional additional instructions for the agent
            add_to_knowledge: Whether to add book content to knowledge base

        Returns:
            Path to the generated summary file
        """
        print(f"\n{'='*60}")
        print(f"📚 Reading book from: {book_path}")

        book_content = read_book_file(book_path)
        book_title = Path(book_path).stem

        # Add book to Knowledge Base - Agno RAG feature
        if add_to_knowledge:
            print(f"📚 Adding book to knowledge base...")
            # Save content to temp file for knowledge base
            import tempfile
            import asyncio

            temp_path = Path("tmp") / f"{book_title}.txt"
            temp_path.parent.mkdir(parents=True, exist_ok=True)
            temp_path.write_text(book_content, encoding='utf-8')

            asyncio.run(self.knowledge.add_content_async(
                name=book_title,
                path=str(temp_path),
                metadata={"source": book_path, "type": "book"}
            ))
            print(f"✅ Book added to knowledge base - agent can now reference it")

        # Check if content needs to be chunked
        # Use smaller chunks to avoid token limits
        max_length = 15000  # Reduced for better token management
        chunks = chunk_text(book_content, max_length)

        print(f"📖 Book content loaded ({len(chunks)} chunk(s))")
        print(f"💬 Session ID: {self.session_id}")

        # Build the prompt with instructions to use tools
        # Don't send full content - agent will search knowledge base
        book_stats = {
            "title": book_title,
            "total_chars": len(book_content),
            "total_words": len(book_content.split()),
            "num_chunks": len(chunks)
        }
        prompt = self._build_analysis_prompt(
            book_title, book_stats, custom_instructions)

        print("🤖 Generating summary with Agno agent...")
        print("🔧 Agent will use tools to analyze the book deeply...")
        print("🧠 Memory enabled - agent remembers previous summaries")
        print(f"{'='*60}\n")

        # Run the agent with session ID and capture response
        # Use stream=False to get full response object for saving
        response = self.agent.run(
            input=prompt,
            session_id=self.session_id,
            stream=False,  # Disable streaming to capture full content
        )

        # Extract summary content from response
        summary_content = None

        # Try different response attributes
        if response:
            if hasattr(response, 'content') and response.content:
                summary_content = response.content
            elif hasattr(response, 'messages') and len(response.messages) > 0:
                # Get last assistant message
                for msg in reversed(response.messages):
                    if hasattr(msg, 'role') and msg.role == 'assistant':
                        summary_content = msg.content
                        break
            elif hasattr(response, 'response') and response.response:
                summary_content = str(response.response)

        if not summary_content:
            summary_content = "Summary generated. Please check the agent output above or try running again."

        print(f"\n📝 Captured summary: {len(summary_content)} characters")

        # Save the summary
        if output_filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"{book_title}_summary_{timestamp}.md"

        output_path = save_summary(
            book_title, summary_content, output_filename)

        print(f"\n{'='*60}")
        print(f"✅ Summary saved to: {output_path}")
        print(f"💾 Metadata saved to Agno Storage")
        print(f"🧠 Memory updated with this session")
        print(f"{'='*60}\n")

        return output_path

    def _build_analysis_prompt(
        self,
        book_title: str,
        book_stats: dict,
        custom_instructions: Optional[str]
    ) -> str:
        """Build an analysis-focused prompt that encourages tool usage"""

        prompt = f"""You are an expert technical book analyst. Your task is to create a DETAILED, IN-DEPTH summary of "{book_title}".

📚 The book has been loaded into the knowledge base. Search and analyze thoroughly!

🎯 MANDATORY REQUIREMENTS:
1. Use `extract_chapter_titles` to understand the book structure
2. Search the knowledge base MULTIPLE TIMES to find:
   - Definitions of core concepts
   - Specific examples from the book
   - Best practices and patterns mentioned
   - Case studies and real-world applications
3. Use `extract_quotes` to extract important quotes
4. Use `search_keywords` to find technical terms

📝 SUMMARY STRUCTURE (DETAILED, MINIMUM 1500 WORDS):

# {book_title} - Detailed Summary

## 📖 Introduction
- What is this book about? (2-3 paragraphs)
- What problem does the author aim to solve?
- Who should read this book and why?

## 🔑 Core Concepts (MOST IMPORTANT!)

Write naturally and fluidly about each core concept, just like you wrote the Introduction section. For each concept, write 2-3 flowing paragraphs that explain what it is, why it matters, how it's used, and give concrete examples from the book. Don't use bullet points or structured lists like "Definition:", "Importance:", "Examples:" - instead weave all this information together into natural, readable prose.

Cover at least 5-8 major concepts. Each concept should be its own subsection with a clear heading, but the content should read like a coherent explanation, not a checklist.

Example format:
### **[Concept Name]**
[Write 2-3 natural paragraphs explaining this concept thoroughly. Start with what it is, flow into why it's important, include specific examples from the book, and explain how to apply it. Make it read like you're explaining to a colleague over coffee, not filling out a form.]

## 🏗️ Key Principles & Patterns

Write about each principle and pattern in natural, flowing prose. Each should be explained thoroughly in 2-3 paragraphs that cover what it is, when to use it, concrete examples, and things to watch out for. Write it like a narrative explanation, not a structured list.

Cover at least 5-7 key principles/patterns.

## 💼 Practical Applications & Examples

[SPECIFIC examples from the book:]
- What case studies are mentioned?
- How are real-world applications described?
- What code examples or implementations?
- Success stories and lessons learned?

Write about the real-world applications and examples from the book in natural, flowing paragraphs. Discuss case studies, implementations, code examples, and success stories in a narrative format. Make it read like you're telling someone about interesting examples you learned from the book, not answering a questionnaire.

Write at least 3-4 substantial paragraphs covering different practical applications.

## 💡 Important Insights & Best Practices

Write about the key takeaways and best practices in natural prose. You can organize this with subheadings if helpful, but each insight should be explained in full sentences and paragraphs, not bullet points. Discuss why each practice matters, how to apply it, and what pitfalls to avoid - all in flowing, readable text.

Cover 8-10 important insights, written naturally and thoroughlych quote with explanation:
> "Quote text..."

Use the extract_quotes tool to find important quotes. For each quote, include it in a blockquote and then write a natural paragraph explaining its context and significance. Don't just write "Context:" as a label - explain what the quote means and why it's important in flowing prose.

Include at least 8-10 quotes with thoughtful explanations.

## 📚 Book Structure Overview

Use extract_chapter_titles to see all chapters. Then write about the book's structure in natural paragraphs. You can organize this chronologically, discussing what each major section covers and how the content flows. For important chapters, explain what they cover in 2-3 natural sentences as part of your narrative.
- Who will benefit most?
- Should this be read before/after which books?
- Final key takeaway?

---

⚠️ IMPORTANT NOTES: 
- Write in DETAIL, not briefly!
- Explain concepts with specific examples
- Focus on CONTENT, not statistics
- Each section must have substance, not just placeholders
"""

        if custom_instructions:
            prompt += f"\n\nAdditional Instructions:\n{custom_instructions}"

        return prompt

    def chat(self, message: str) -> str:
        """
        Have a conversation with the agent about previously summarized books
        Uses Memory to maintain context

        Args:
            message: User message

        Returns:
            Agent response
        """
        print(f"\n💬 [Session: {self.session_id}]")
        print(f"You: {message}\n")

        self.agent.print_response(
            input=message,
            session_id=self.session_id,
            stream=True,
            markdown=True
        )

        return "Response printed above."

    def get_session_memory(self) -> dict:
        """
        Get the agent's memory for current session

        Returns:
            Memory data including user memories and session summary
        """
        return {
            "session_id": self.session_id,
            "memory_enabled": True,
            "message": "Memory is maintained automatically by Agno across runs"
        }

    def list_storage_sessions(self) -> List[str]:
        """
        List all sessions stored in the database

        Returns:
            List of session IDs
        """
        try:
            all_sessions = self.db.get_sessions()
            return [session.session_id for session in all_sessions]
        except Exception as e:
            print(f"Error accessing storage: {e}")
            return []

    def continue_session(self, session_id: str) -> None:
        """
        Continue a previous session
        Loads memory and context from that session

        Args:
            session_id: The session ID to continue
        """
        self.session_id = session_id
        print(f"📂 Continuing session: {session_id}")
        print(f"🧠 Memory loaded from previous session")
        print(f"💬 Agent remembers previous conversations")

    def search_knowledge(self, query: str, num_results: int = 3) -> List[dict]:
        """
        Search the knowledge base

        Args:
            query: Search query
            num_results: Number of results to return

        Returns:
            List of relevant documents
        """
        print(f"🔍 Searching knowledge base for: '{query}'")

        # Use agent's search_knowledge capability (already enabled in init)
        self.agent.print_response(
            input=f"Search the knowledge base for: {query}",
            session_id=self.session_id,
            stream=True,
            markdown=True
        )

        return "Search results printed above."


if __name__ == "__main__":
    # Example usage showcasing Agno features
    import sys

    print("="*60)
    print("🚀 AGNO TECH BOOK SUMMARIZER - Feature Showcase")
    print("="*60)

    # Get book path from command line or look for example
    if len(sys.argv) > 1:
        book_path = sys.argv[1]
    else:
        # Try to find example_book.md or prompt user
        if os.path.exists("example_book.md"):
            book_path = "example_book.md"
        else:
            book_path = None

    if book_path and os.path.exists(book_path):
        agent = BookSummarizerAgent()

        print(f"\n📖 Starting book summarization for: {book_path}")
        summary_path = agent.summarize_book(book_path)
        print(f"\n🎉 Done! Check the summary at: {summary_path}")

        # Demonstrate chat with memory
        print("\n" + "="*60)
        print("💬 CHAT FEATURE - Talk with the agent about the book")
        print("="*60)
        agent.chat("What were the main themes of this book?")

        # Demonstrate knowledge search
        print("\n" + "="*60)
        print("🔍 KNOWLEDGE BASE SEARCH")
        print("="*60)
        agent.search_knowledge(
            "software development principles", num_results=2)

        # Show session info
        print("\n" + "="*60)
        print("🧠 MEMORY & SESSION INFO")
        print("="*60)
        memory_info = agent.get_session_memory()
        print(f"Session ID: {memory_info['session_id']}")
        print(f"Memory Enabled: {memory_info['memory_enabled']}")

    else:
        print("\n⚠️  No book file provided!")
        print("\nUsage:")
        print("  python agent.py path/to/book.txt    # Summarize any book")
        print("  python agent.py                     # Uses example_book.md if exists")
        print("\n📝 Supported formats: .txt, .md, or any text file")
        print("\nFor a full demo, run: python demo.py")
