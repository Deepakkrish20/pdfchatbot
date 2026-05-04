"""PDF loading and text extraction module."""

from pathlib import Path
from typing import Optional
import logging

from pypdf import PdfReader

logger = logging.getLogger(__name__)


def load_pdf(file_path: str | Path) -> Optional[str]:
    """
    Extract text from a PDF file.

    Args:
        file_path: Path to the PDF file

    Returns:
        Extracted text from the PDF, or None if extraction fails

    Raises:
        FileNotFoundError: If PDF file does not exist
        ValueError: If file is not a valid PDF
    """
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"PDF file not found: {file_path}")

    if file_path.suffix.lower() != ".pdf":
        raise ValueError(f"File is not a PDF: {file_path}")

    try:
        logger.info(f"Loading PDF: {file_path}")
        pdf_reader = PdfReader(file_path)

        if len(pdf_reader.pages) == 0:
            logger.warning(f"PDF is empty: {file_path}")
            return ""

        text = ""
        for page_num, page in enumerate(pdf_reader.pages):
            try:
                page_text = page.extract_text()
                text += page_text + "\n"
            except Exception as e:
                logger.warning(f"Error extracting text from page {page_num + 1}: {e}")
                continue

        if not text.strip():
            logger.warning(f"No text extracted from PDF: {file_path}")
            return ""

        logger.info(f"Successfully extracted {len(text)} characters from PDF")
        return text

    except Exception as e:
        logger.error(f"Error loading PDF {file_path}: {e}")
        raise
