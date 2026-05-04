#!/usr/bin/env python
"""Test all imports."""

try:
    import langchain
    print("✅ langchain imported")
    
    import langchain_core
    print("✅ langchain_core imported")
    
    import langchain_community
    print("✅ langchain_community imported")
    
    import langchain_text_splitters
    print("✅ langchain_text_splitters imported")
    
    import faiss
    print("✅ faiss imported")
    
    import sentence_transformers
    print("✅ sentence_transformers imported")
    
    import transformers
    print("✅ transformers imported")
    
    import pypdf
    print("✅ pypdf imported")
    
    import dotenv
    print("✅ dotenv imported")
    
    print("\n✅ ALL IMPORTS SUCCESSFUL!")
    
except Exception as e:
    print(f"❌ Import failed: {e}")
    import traceback
    traceback.print_exc()
