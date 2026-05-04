#!/usr/bin/env python3
"""
Streamlit UI Launcher for PDF AI Assistant
Run this to start the premium web interface
"""

import subprocess
import sys
from pathlib import Path

print("""
╔════════════════════════════════════════════════════════════════════╗
║           PDF AI ASSISTANT - PREMIUM STREAMLIT UI (2026)           ║
╚════════════════════════════════════════════════════════════════════╝

🎨 DESIGN FEATURES:
   ✓ Deep blue glass-panel theme
   ✓ Premium modern UI
   ✓ Smooth interactions
   ✓ Responsive layout
   ✓ Professional typography

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📦 CHECKING DEPENDENCIES...

""")

# Check if streamlit is installed
try:
    import streamlit
    print("✅ Streamlit installed")
except ImportError:
    print("❌ Streamlit not found. Installing...")
    subprocess.check_call(
        [sys.executable, "-m", "pip", "install", "-q", "streamlit>=1.28.0"]
    )
    print("✅ Streamlit installed")

print("\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n")

# Get the project root
project_root = Path(__file__).parent

# Launch streamlit
print("🚀 Starting Streamlit app...\n")
print("   Opening browser at: http://localhost:8501")
print("   Press Ctrl+C to stop\n")
print("━" * 70 + "\n")

subprocess.run(
    [sys.executable, "-m", "streamlit", "run", str(project_root / "app_ui.py")],
    cwd=str(project_root),
)
