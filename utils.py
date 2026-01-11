"""
Utility functions for the Book Summarizer Agent
Handles file I/O, text processing, and formatting
"""

import os
from pathlib import Path
from typing import List


def read_book_file(file_path: str) -> str:
    """
    Read book content from a file (supports TXT, MD, and PDF)

    Args:
        file_path: Path to the book file

    Returns:
        Book content as string

    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If file format is not supported
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Book file not found: {file_path}")

    # Check file extension
    ext = path.suffix.lower()

    # Read PDF files
    if ext == '.pdf':
        try:
            from pypdf import PdfReader
            reader = PdfReader(file_path)
            content = ""
            total_pages = len(reader.pages)
            print(f"📄 Reading PDF: {total_pages} pages...")

            for i, page in enumerate(reader.pages, 1):
                if i % 10 == 0:
                    print(f"   Progress: {i}/{total_pages} pages")
                text = page.extract_text()
                if text:
                    content += text + "\n\n"

            print(f"✅ PDF read complete: {len(content)} characters")

        except ImportError:
            raise ImportError(
                "pypdf not installed. Install it with: pip install pypdf"
            )
        except Exception as e:
            raise ValueError(f"Error reading PDF file: {e}")

    # Read text files
    elif ext in ['.txt', '.md', '.markdown']:
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()

    else:
        raise ValueError(
            f"Unsupported file format: {ext}. "
            f"Supported formats: .txt, .md, .markdown, .pdf"
        )

    if not content.strip():
        raise ValueError(f"Book file is empty: {file_path}")

    return content


def save_summary(book_title: str, summary_content: str, filename: str) -> str:
    """
    Save summary to a markdown file

    Args:
        book_title: Title of the book
        summary_content: The summary text
        filename: Name for the output file

    Returns:
        Path to the saved file
    """
    # Create summaries directory if it doesn't exist
    output_dir = Path("summaries")
    output_dir.mkdir(exist_ok=True)

    # Ensure filename has .md extension
    if not filename.endswith('.md'):
        filename += '.md'

    output_path = output_dir / filename

    # Write the summary with metadata
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(summary_content)

    return str(output_path)


def chunk_text(text: str, max_length: int = 50000) -> List[str]:
    """
    Split text into chunks if it exceeds max_length
    Tries to split at paragraph boundaries for better context

    Args:
        text: Text to chunk
        max_length: Maximum length per chunk

    Returns:
        List of text chunks
    """
    if len(text) <= max_length:
        return [text]

    chunks = []
    paragraphs = text.split('\n\n')
    current_chunk = []
    current_length = 0

    for paragraph in paragraphs:
        para_length = len(paragraph)

        # If single paragraph is too large, split it
        if para_length > max_length:
            # Save current chunk if exists
            if current_chunk:
                chunks.append('\n\n'.join(current_chunk))
                current_chunk = []
                current_length = 0

            # Split large paragraph by sentences or words
            chunks.extend(_split_large_paragraph(paragraph, max_length))
            continue

        # If adding this paragraph would exceed limit, save current chunk
        if current_length + para_length > max_length and current_chunk:
            chunks.append('\n\n'.join(current_chunk))
            current_chunk = [paragraph]
            current_length = para_length
        else:
            current_chunk.append(paragraph)
            current_length += para_length + 2  # +2 for \n\n

    # Add remaining chunk
    if current_chunk:
        chunks.append('\n\n'.join(current_chunk))

    return chunks


def _split_large_paragraph(paragraph: str, max_length: int) -> List[str]:
    """
    Split a large paragraph into smaller chunks

    Args:
        paragraph: The paragraph to split
        max_length: Maximum length per chunk

    Returns:
        List of paragraph chunks
    """
    chunks = []

    # Try splitting by sentences first
    sentences = paragraph.split('. ')
    current_chunk = []
    current_length = 0

    for sentence in sentences:
        sentence_length = len(sentence)

        if current_length + sentence_length > max_length and current_chunk:
            chunks.append('. '.join(current_chunk) + '.')
            current_chunk = [sentence]
            current_length = sentence_length
        else:
            current_chunk.append(sentence)
            current_length += sentence_length + 2  # +2 for '. '

    if current_chunk:
        chunks.append('. '.join(current_chunk))

    return chunks


def estimate_tokens(text: str) -> int:
    """
    Rough estimation of token count

    Args:
        text: Text to estimate

    Returns:
        Estimated token count
    """
    # Rough estimate: 1 token ≈ 4 characters for English text
    return len(text) // 4


def format_file_size(file_path: str) -> str:
    """
    Get human-readable file size

    Args:
        file_path: Path to the file

    Returns:
        Formatted file size string
    """
    size_bytes = os.path.getsize(file_path)

    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0

    return f"{size_bytes:.2f} TB"


def sanitize_filename(filename: str) -> str:
    """
    Remove invalid characters from filename

    Args:
        filename: Original filename

    Returns:
        Sanitized filename
    """
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    return filename


if __name__ == "__main__":
    test_text = "This is a test paragraph.\n\n" * 1000
    chunks = chunk_text(test_text, max_length=1000)
    print(f"Text split into {len(chunks)} chunks")
    print(f"Estimated tokens: {estimate_tokens(test_text)}")
