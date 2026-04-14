#!/usr/bin/env python
"""Test script to verify LLM client works from any directory."""

import sys
from pathlib import Path

# Add backend to path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

print(f"Testing from: {Path.cwd()}")
print(f"Backend dir: {backend_dir}")

try:
    from app.services.llm_client import get_llm
    print("✓ Import successful")
    
    llm = get_llm()
    print("✓ LLM initialized successfully")
    print("\nYou can now use the llm object to make queries.")
    
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()
