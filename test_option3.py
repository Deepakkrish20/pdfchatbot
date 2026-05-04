#!/usr/bin/env python3
"""Interactive test with simulated input."""

import sys
from pathlib import Path
import warnings

# Suppress warnings
warnings.filterwarnings("ignore")

# Add paths
sys.path.insert(0, str(Path(__file__).parent))

from app.main import PDFAssistantCLI

def test_summarize_directly():
    """Test summarization directly."""
    cli = PDFAssistantCLI()
    
    # First load PDF
    print("Step 1: Loading PDF...")
    print("-" * 60)
    
    from app.config import DEFAULT_PDF_PATH
    if DEFAULT_PDF_PATH.exists():
        from app.pdf_loader import load_pdf
        from app.text_splitter import split_text_into_chunks
        from app.vector_store import VectorStoreManager
        from app.qa_chain import RAGChain
        from app.summarizer import DocumentSummarizer
        from app.config import (
            EMBEDDING_MODEL, LLM_MODEL, SUMMARIZATION_MODEL,
            CHUNK_SIZE, CHUNK_OVERLAP, VECTOR_STORE_DIR, TOP_K_RETRIEVAL
        )
        
        # Load PDF
        cli.pdf_text = load_pdf(str(DEFAULT_PDF_PATH))
        print(f"✅ PDF loaded: {len(cli.pdf_text)} chars")
        
        # Split and create vector store
        text_chunks = split_text_into_chunks(cli.pdf_text, CHUNK_SIZE, CHUNK_OVERLAP)
        store_path = VECTOR_STORE_DIR / "faiss_index"
        cli.vector_store_manager = VectorStoreManager(EMBEDDING_MODEL, store_path)
        cli.vector_store_manager.create_vector_store(text_chunks)
        print(f"✅ Vector store created with {len(text_chunks)} chunks")
        
        # Initialize RAG and summarizer
        cli.rag_chain = RAGChain(cli.vector_store_manager, LLM_MODEL)
        cli.summarizer = DocumentSummarizer(SUMMARIZATION_MODEL)
        print("✅ RAG chain and summarizer initialized\n")
        
        # Test summarization
        print("Step 2: Testing Summarization (Option 3)...")
        print("-" * 60)
        cli.summarize_pdf()
        
        print("\n✅ TEST COMPLETE")
    else:
        print("❌ sample.pdf not found")

if __name__ == "__main__":
    test_summarize_directly()
