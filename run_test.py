#!/usr/bin/env python
"""Test main app execution."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

try:
    print("Starting PDF AI Assistant...\n")
    from app.main import PDFAssistantCLI
    
    cli = PDFAssistantCLI()
    print("✅ Application initialized successfully!")
    print("✅ Ready to use")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
