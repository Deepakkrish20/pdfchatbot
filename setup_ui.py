#!/usr/bin/env python3
"""
Setup & Validation Script for Streamlit UI
Checks all dependencies and configurations
"""

import sys
from pathlib import Path

print("""
╔════════════════════════════════════════════════════════════════════╗
║     PDF AI ASSISTANT - STREAMLIT UI SETUP & VALIDATION             ║
╚════════════════════════════════════════════════════════════════════╝

""")

success_count = 0
total_checks = 0

def check(description: str, module_name: str = None, condition: callable = None):
    """Check a requirement."""
    global success_count, total_checks
    total_checks += 1
    
    try:
        if condition:
            result = condition()
        elif module_name:
            __import__(module_name)
            result = True
        else:
            result = False
        
        if result:
            print(f"  ✅ {description}")
            success_count += 1
        else:
            print(f"  ❌ {description}")
    except Exception as e:
        print(f"  ❌ {description}: {e}")

# System checks
print("🔍 CHECKING SYSTEM REQUIREMENTS...\n")

check("Python 3.8+", condition=lambda: sys.version_info >= (3, 8))

# Backend dependencies
print("\n📦 CHECKING BACKEND DEPENDENCIES...\n")

check("LangChain", "langchain")
check("LangChain Community", "langchain_community")
check("LangChain Text Splitters", "langchain_text_splitters")
check("FAISS", "faiss")
check("Sentence Transformers", "sentence_transformers")
check("PyPDF", "pypdf")
check("Transformers", "transformers")
check("python-dotenv", "dotenv")

# Streamlit & UI dependencies
print("\n🎨 CHECKING STREAMLIT DEPENDENCIES...\n")

check("Streamlit", "streamlit")

# File checks
print("\n📁 CHECKING PROJECT FILES...\n")

project_root = Path(__file__).parent
check("app_ui.py exists", condition=lambda: (project_root / "app_ui.py").exists())
check("launch_ui.py exists", condition=lambda: (project_root / "launch_ui.py").exists())
check("run.py exists", condition=lambda: (project_root / "run.py").exists())
check("app/ directory exists", condition=lambda: (project_root / "app").is_dir())
check("data/ directory exists", condition=lambda: (project_root / "data").is_dir())
check("sample.pdf exists", condition=lambda: (project_root / "data" / "sample.pdf").exists())

# Backend module checks
print("\n🔧 CHECKING BACKEND MODULES...\n")

sys.path.insert(0, str(project_root))

modules_to_check = [
    ("config.py", "app.config"),
    ("pdf_loader.py", "app.pdf_loader"),
    ("text_splitter.py", "app.text_splitter"),
    ("embeddings.py", "app.embeddings"),
    ("vector_store.py", "app.vector_store"),
    ("qa_chain.py", "app.qa_chain"),
    ("summarizer.py", "app.summarizer"),
    ("main.py", "app.main"),
]

for filename, module_path in modules_to_check:
    check(f"{filename}", module_path)

# Summary
print("\n" + "=" * 70)
print(f"\n📊 VALIDATION RESULTS: {success_count}/{total_checks} checks passed\n")

if success_count == total_checks:
    print("""
✨ ALL CHECKS PASSED! 🎉

Your system is ready to run the Streamlit UI.

🚀 TO START:

   Option 1 (Recommended):
   python launch_ui.py

   Option 2 (Direct):
   streamlit run app_ui.py

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📖 Features:
   • Premium glass-panel design
   • Deep blue theme (#020C1B)
   • Real-time Q&A with RAG
   • Document summarization
   • PDF upload support
   • Clean, modern UI

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    """)
else:
    missing = total_checks - success_count
    print(f"""
⚠️  {missing} CHECK(S) FAILED

Missing dependencies found. Follow these steps:

1. Install missing backend dependencies:
   pip install langchain langchain-community langchain-text-splitters
   pip install faiss-cpu sentence-transformers pypdf transformers

2. Install Streamlit (if not installed):
   pip install streamlit>=1.28.0

3. After installation, run setup again:
   python setup_ui.py

4. Then start the app:
   python launch_ui.py

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    """)

print("\n")
