#!/usr/bin/env python
"""
PDF AI Assistant - Entry Point
Run this script directly without any issues.
"""

import sys
import os
import warnings
from pathlib import Path

# Suppress warnings for clean output
warnings.filterwarnings("ignore", category=DeprecationWarning, module="langchain")
warnings.filterwarnings("ignore", category=UserWarning)
os.environ["PYTHONWARNINGS"] = "ignore"

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

if __name__ == "__main__":
    try:
        from app.main import PDFAssistantCLI
        
        cli = PDFAssistantCLI()
        cli.run()
        
    except KeyboardInterrupt:
        print("\n\n👋 Interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
