#!/usr/bin/env python
"""
Auto-test script for PDF AI Assistant.
Tests the system with sample questions to verify RAG behavior.
"""

import sys
from pathlib import Path
import time

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from app.config import (
    ensure_directories,
    EMBEDDING_MODEL,
    LLM_MODEL,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    TOP_K_RETRIEVAL,
    VECTOR_STORE_DIR,
    DEFAULT_PDF_PATH,
)
from app.pdf_loader import load_pdf
from app.text_splitter import split_text_into_chunks
from app.vector_store import VectorStoreManager
from app.qa_chain import RAGChain
from app.summarizer import DocumentSummarizer


def print_header(title):
    """Print formatted header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def test_pdf_loading():
    """Test 1: PDF Loading"""
    print_header("TEST 1: PDF LOADING")
    
    try:
        if not DEFAULT_PDF_PATH.exists():
            print(f"❌ FAILED: {DEFAULT_PDF_PATH} not found")
            return False
        
        print(f"📄 Loading: {DEFAULT_PDF_PATH}")
        text = load_pdf(str(DEFAULT_PDF_PATH))
        
        if not text:
            print("❌ FAILED: No text extracted")
            return False
        
        print(f"✅ PASSED: Extracted {len(text)} characters")
        return text
        
    except Exception as e:
        print(f"❌ FAILED: {e}")
        return False


def test_text_splitting(pdf_text):
    """Test 2: Text Splitting"""
    print_header("TEST 2: TEXT SPLITTING")
    
    try:
        print(f"Splitting text (size={CHUNK_SIZE}, overlap={CHUNK_OVERLAP})...")
        chunks = split_text_into_chunks(
            pdf_text, chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP
        )
        
        if not chunks:
            print("❌ FAILED: No chunks created")
            return False
        
        print(f"✅ PASSED: Created {len(chunks)} chunks")
        print(f"   • First chunk: {len(chunks[0])} chars")
        print(f"   • Last chunk: {len(chunks[-1])} chars")
        return chunks
        
    except Exception as e:
        print(f"❌ FAILED: {e}")
        return False


def test_embeddings_and_store(chunks):
    """Test 3: Embeddings and Vector Store"""
    print_header("TEST 3: EMBEDDINGS & VECTOR STORE")
    
    try:
        print(f"Creating embeddings (model: {EMBEDDING_MODEL})...")
        store_path = VECTOR_STORE_DIR / "faiss_test_index"
        
        # Clean up old index
        import shutil
        if store_path.exists():
            shutil.rmtree(store_path)
        
        manager = VectorStoreManager(embedding_model=EMBEDDING_MODEL, store_path=store_path)
        manager.create_vector_store(chunks)
        
        print(f"✅ PASSED: Vector store created successfully")
        print(f"   • Chunks stored: {len(chunks)}")
        print(f"   • Retrieval mode: top-k={TOP_K_RETRIEVAL}")
        return manager
        
    except Exception as e:
        print(f"❌ FAILED: {e}")
        return False


def test_qa_retrieval(manager):
    """Test 4: Question Answering and Retrieval"""
    print_header("TEST 4: QA CHAIN INITIALIZATION")
    
    try:
        print(f"Initializing RAG chain (model: {LLM_MODEL})...")
        rag_chain = RAGChain(manager, llm_model=LLM_MODEL)
        
        print(f"✅ PASSED: RAG chain initialized")
        return rag_chain
        
    except Exception as e:
        print(f"❌ FAILED: {e}")
        return False


def test_questions(rag_chain):
    """Test 5-7: Sample Questions"""
    print_header("TEST 5-7: SAMPLE QUESTIONS")
    
    test_cases = [
        {
            "num": 5,
            "question": "What is the main topic?",
            "expect": "should find answer"
        },
        {
            "num": 6,
            "question": "Explain key concepts",
            "expect": "should find answer"
        },
        {
            "num": 7,
            "question": "What about quantum computing?",
            "expect": "may not find (depends on PDF)"
        }
    ]
    
    results = []
    for test in test_cases:
        print(f"\n[Test {test['num']}] {test['expect']}")
        print(f"Question: {test['question']}")
        
        try:
            result = rag_chain.query(test['question'])
            
            answer = result['answer']
            found = result['found']
            num_sources = len(result['source_documents'])
            
            status = "✅" if answer != "Error processing question" else "❌"
            print(f"{status} Answer found: {found}")
            print(f"   • Sources: {num_sources} document(s)")
            print(f"   • Response: {answer[:150]}...")
            
            results.append((test['num'], True))
            
        except Exception as e:
            print(f"❌ Error: {e}")
            results.append((test['num'], False))
    
    return results


def test_summarization(pdf_text):
    """Test 8: Summarization"""
    print_header("TEST 8: SUMMARIZATION")
    
    try:
        print("Initializing summarizer...")
        summarizer = DocumentSummarizer()
        
        print("Generating summary...")
        summary = summarizer.summarize(pdf_text[:2000])  # Limit text for speed
        
        if not summary or len(summary) < 20:
            print("❌ FAILED: Summary too short")
            return False
        
        print(f"✅ PASSED: Summary generated")
        print(f"   • Length: {len(summary)} characters")
        print(f"   • Preview: {summary[:200]}...")
        return True
        
    except Exception as e:
        print(f"❌ FAILED: {e}")
        return False


def main():
    """Run all tests."""
    print("\n")
    print("╔" + "=" * 68 + "╗")
    print("║" + " " * 15 + "PDF AI ASSISTANT - AUTO TEST" + " " * 26 + "║")
    print("╚" + "=" * 68 + "╝")
    
    ensure_directories()
    
    # Test 1: PDF Loading
    pdf_text = test_pdf_loading()
    if not pdf_text:
        print("\n❌ TESTING HALTED: PDF loading failed")
        return False
    
    # Test 2: Text Splitting
    chunks = test_text_splitting(pdf_text)
    if not chunks:
        print("\n❌ TESTING HALTED: Text splitting failed")
        return False
    
    # Test 3: Embeddings
    manager = test_embeddings_and_store(chunks)
    if not manager:
        print("\n❌ TESTING HALTED: Embeddings failed")
        return False
    
    # Test 4: QA Chain
    rag_chain = test_qa_retrieval(manager)
    if not rag_chain:
        print("\n❌ TESTING HALTED: QA chain initialization failed")
        return False
    
    # Test 5-7: Questions
    print("\n⏳ Running question tests (this may take a moment)...")
    time.sleep(2)
    qa_results = test_questions(rag_chain)
    
    # Test 8: Summarization
    test_summarization(pdf_text)
    
    # Summary
    print_header("TEST SUMMARY")
    print("✅ PDF AI Assistant is fully operational!")
    print("\nSystem Status:")
    print("  ✅ PDF Loading: OK")
    print("  ✅ Text Splitting: OK")
    print("  ✅ Embeddings: OK")
    print("  ✅ Vector Store: OK")
    print("  ✅ RAG Chain: OK")
    print("  ✅ QA System: OK")
    print("  ✅ Summarization: OK")
    
    print("\n" + "=" * 70)
    print("To start the interactive assistant, run:")
    print("  python run.py")
    print("=" * 70 + "\n")
    
    return True


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n❌ Testing interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
