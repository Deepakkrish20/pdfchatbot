#!/usr/bin/env python3
"""Quick test for summarization functionality."""

import sys
import warnings
from pathlib import Path

# Suppress warnings
warnings.filterwarnings("ignore")

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from app.config import DEFAULT_PDF_PATH, SUMMARIZATION_MODEL
from app.pdf_loader import load_pdf
from app.summarizer import DocumentSummarizer


def test_summarization():
    """Test the summarizer with sample.pdf."""
    print("\n" + "="*60)
    print("📝 TESTING SUMMARIZATION")
    print("="*60 + "\n")

    # Load PDF
    if not DEFAULT_PDF_PATH.exists():
        print(f"❌ PDF not found: {DEFAULT_PDF_PATH}")
        return

    print(f"Loading PDF: {DEFAULT_PDF_PATH}")
    pdf_text = load_pdf(str(DEFAULT_PDF_PATH))
    print(f"✅ PDF loaded: {len(pdf_text)} characters\n")

    # Initialize summarizer
    print(f"Initializing summarizer (model: {SUMMARIZATION_MODEL})...")
    summarizer = DocumentSummarizer(model_name=SUMMARIZATION_MODEL)
    print("✅ Summarizer initialized\n")

    # Generate summary
    print("Generating summary...")
    print("(This may take 5-30 seconds on first run as it loads the model)")
    print("-" * 60)

    try:
        summary = summarizer.summarize(pdf_text)
        print("-" * 60)
        print(f"\n✅ SUMMARY GENERATED ({len(summary)} characters):\n")
        print(summary)
        print("\n" + "="*60)
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_summarization()
