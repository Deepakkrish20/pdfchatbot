"""Text splitting module for document chunking."""

import logging
from typing import List

from langchain_text_splitters import RecursiveCharacterTextSplitter

logger = logging.getLogger(__name__)


def split_text_into_chunks(
    text: str, chunk_size: int = 1000, chunk_overlap: int = 200
) -> List[str]:
    """
    Split text into overlapping chunks using RecursiveCharacterTextSplitter.

    Args:
        text: The input text to split
        chunk_size: Size of each chunk in characters
        chunk_overlap: Number of overlapping characters between chunks

    Returns:
        List of text chunks

    Raises:
        ValueError: If text is empty or chunk_size is invalid
    """
    if not text or not text.strip():
        raise ValueError("Input text cannot be empty")

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than 0")

    if chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be less than chunk_size")

    try:
        logger.info(
            f"Splitting text into chunks (size={chunk_size}, overlap={chunk_overlap})"
        )

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", " ", ""],
        )

        chunks = splitter.split_text(text)

        logger.info(f"Text split into {len(chunks)} chunks")
        return chunks

    except Exception as e:
        logger.error(f"Error splitting text: {e}")
        raise
