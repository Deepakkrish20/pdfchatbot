#!/usr/bin/env python
"""Quick test of Q&A and summarization."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.config import (
    EMBEDDING_MODEL,
    LLM_MODEL,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    VECTOR_STORE_DIR,
    DEFAULT_PDF_PATH,
)
from app.pdf_loader import load_pdf
from app.text_splitter import split_text_into_chunks
from app.vector_store import VectorStoreManager
from app.qa_chain import RAGChain
from app.summarizer import DocumentSummarizer

print("=" * 70)
print("QUICK TEST: Q&A and SUMMARIZATION")
print("=" * 70)

# Load PDF
print("\n📄 Loading PDF...")
pdf_text = load_pdf(str(DEFAULT_PDF_PATH))
print(f"✅ Loaded {len(pdf_text)} characters")

# Split
print("\n✂️ Splitting text...")
chunks = split_text_into_chunks(pdf_text, CHUNK_SIZE, CHUNK_OVERLAP)
print(f"✅ Created {len(chunks)} chunks")

# Embeddings
print("\n🔢 Creating embeddings...")
import shutil
store_path = VECTOR_STORE_DIR / "test_index"
if store_path.exists():
    shutil.rmtree(store_path)
manager = VectorStoreManager(EMBEDDING_MODEL, store_path)
manager.create_vector_store(chunks)
print(f"✅ Vector store ready")

# RAG Chain
print("\n⚙️ Initializing RAG chain...")
rag = RAGChain(manager, LLM_MODEL)
print(f"✅ RAG chain ready")

# Test Q&A
print("\n" + "=" * 70)
print("TEST 1: SHORT Q&A")
print("=" * 70)
question = "Tell me in 1 line about AI"
print(f"Q: {question}")
result = rag.query(question)
print(f"A: {result['answer'][:200]}")
print(f"✅ Found: {result['found']}")

# Test Summarization
print("\n" + "=" * 70)
print("TEST 2: SUMMARIZATION")
print("=" * 70)
print("Summarizing PDF...")
summarizer = DocumentSummarizer()
summary = summarizer.summarize(pdf_text)
print(f"✅ Summary generated ({len(summary)} chars):")
print(summary[:300])

print("\n" + "=" * 70)
print("✅ ALL TESTS COMPLETED")
print("=" * 70)
