"""
Custom tools/functions for the Book Summarizer Agent
These tools extend the agent's capabilities
"""

from pathlib import Path
import re
from datetime import datetime


def extract_quotes(text: str, max_quotes: int = 10) -> list[str]:
    """
    Extract notable quotes from book text

    Args:
        text: Book content
        max_quotes: Maximum number of quotes to extract

    Returns:
        List of extracted quotes
    """
    # Look for text in quotes or after emphasis markers
    quote_patterns = [
        r'"([^"]{30,200})"',  # Text in double quotes
        r"'([^']{30,200})'",  # Text in single quotes
        r'\*\*([^*]{30,200})\*\*',  # Bold text
        r'> ([^\n]{30,200})',  # Blockquotes
    ]

    quotes = []
    for pattern in quote_patterns:
        matches = re.findall(pattern, text)
        quotes.extend(matches[:max_quotes])
        if len(quotes) >= max_quotes:
            break

    return quotes[:max_quotes]


def count_words(text: str) -> dict:
    """
    Count words and estimate reading time

    Args:
        text: Text to analyze

    Returns:
        Dictionary with word count, character count, and reading time
    """
    words = len(text.split())
    chars = len(text)
    # Average reading speed: 200-250 words per minute
    reading_time_minutes = words / 225

    return {
        "word_count": words,
        "character_count": chars,
        "estimated_reading_time_minutes": round(reading_time_minutes, 1),
        "estimated_reading_time_hours": round(reading_time_minutes / 60, 1)
    }


def extract_chapter_titles(text: str) -> list[str]:
    """
    Extract chapter titles from markdown text

    Args:
        text: Markdown formatted text

    Returns:
        List of chapter titles
    """
    # Match markdown headers (# Chapter, ## Section, etc.)
    patterns = [
        r'^#\s+(.+)$',  # H1 headers
        r'^##\s+(.+)$',  # H2 headers
    ]

    chapters = []
    for line in text.split('\n'):
        for pattern in patterns:
            match = re.match(pattern, line.strip())
            if match:
                chapters.append(match.group(1))
                break

    return chapters


def extract_code_snippets(text: str) -> list[dict]:
    """
    Extract code snippets from markdown

    Args:
        text: Markdown text

    Returns:
        List of code snippets with language and content
    """
    # Match markdown code blocks
    pattern = r'```(\w+)?\n(.*?)```'
    matches = re.findall(pattern, text, re.DOTALL)

    snippets = []
    for lang, code in matches:
        snippets.append({
            "language": lang or "unknown",
            "code": code.strip(),
            "lines": len(code.strip().split('\n'))
        })

    return snippets


def analyze_book_structure(text: str) -> dict:
    """
    Analyze the structure of a book

    Args:
        text: Book content

    Returns:
        Dictionary with structural analysis
    """
    stats = count_words(text)
    chapters = extract_chapter_titles(text)
    code_snippets = extract_code_snippets(text)
    quotes = extract_quotes(text)

    return {
        "statistics": stats,
        "chapter_count": len(chapters),
        "chapters": chapters,
        "code_snippet_count": len(code_snippets),
        "notable_quotes_count": len(quotes),
        "has_code_examples": len(code_snippets) > 0,
    }


def search_keywords(text: str, keywords: list[str]) -> dict:
    """
    Search for specific keywords in the text

    Args:
        text: Text to search
        keywords: List of keywords to find

    Returns:
        Dictionary with keyword counts and context
    """
    results = {}
    text_lower = text.lower()

    for keyword in keywords:
        keyword_lower = keyword.lower()
        count = text_lower.count(keyword_lower)

        # Find context (surrounding text)
        contexts = []
        if count > 0:
            # Find up to 3 examples with context
            pattern = r'.{0,50}' + re.escape(keyword_lower) + r'.{0,50}'
            matches = re.findall(pattern, text_lower, re.IGNORECASE)
            contexts = matches[:3]

        results[keyword] = {
            "count": count,
            "contexts": contexts
        }

    return results


def generate_summary_metadata(book_path: str, summary_content: str) -> dict:
    """
    Generate metadata for a summary

    Args:
        book_path: Path to original book
        summary_content: Generated summary text

    Returns:
        Metadata dictionary
    """
    book_file = Path(book_path)
    summary_stats = count_words(summary_content)

    return {
        "book_filename": book_file.name,
        "book_size_bytes": book_file.stat().st_size if book_file.exists() else 0,
        "summary_word_count": summary_stats["word_count"],
        "summary_reading_time": summary_stats["estimated_reading_time_minutes"],
        "generated_at": datetime.now().isoformat(),
    }
