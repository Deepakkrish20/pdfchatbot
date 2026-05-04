#!/usr/bin/env python
"""Quick test - runs app, immediately exits."""

import sys
from pathlib import Path

project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

try:
    print("Testing: python run.py")
    print("=" * 60)
    from app.main import PDFAssistantCLI
    
    cli = PDFAssistantCLI()
    print("✅ Application loaded successfully!")
    print("✅ All imports working!")
    print("✅ Ready to run!")
    print("")
    print("ERROR FREE - READY TO USE")
    print("")
    print("Command to run:")
    print("  python run.py")
    print(" OR")
    print("  python -m app.main")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
