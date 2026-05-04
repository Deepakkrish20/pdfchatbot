#!/usr/bin/env python
"""Test app module imports and initialization."""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

try:
    print("Testing app module imports...\n")
    
    print("1. Importing config...")
    from app.config import ensure_directories
    ensure_directories()
    print("   ✅ config imported")
    
    print("2. Importing pdf_loader...")
    from app.pdf_loader import load_pdf
    print("   ✅ pdf_loader imported")
    
    print("3. Importing text_splitter...")
    from app.text_splitter import split_text_into_chunks
    print("   ✅ text_splitter imported")
    
    print("4. Importing embeddings...")
    from app.embeddings import EmbeddingsManager
    print("   ✅ embeddings imported")
    
    print("5. Importing vector_store...")
    from app.vector_store import VectorStoreManager
    print("   ✅ vector_store imported")
    
    print("6. Importing qa_chain...")
    from app.qa_chain import RAGChain
    print("   ✅ qa_chain imported")
    
    print("7. Importing summarizer...")
    from app.summarizer import DocumentSummarizer
    print("   ✅ summarizer imported")
    
    print("8. Importing main...")
    from app.main import PDFAssistantCLI
    print("   ✅ main imported")
    
    print("\n✅ ALL APP MODULES IMPORTED SUCCESSFULLY!")
    print("Application is ready to run.")
    
except Exception as e:
    print(f"\n❌ Import failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
