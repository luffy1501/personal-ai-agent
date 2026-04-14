#!/usr/bin/env python
"""Test script to verify LLM works with conversational task."""

import sys
from pathlib import Path

# Add backend to path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

print("Testing LLM with conversational task...")

try:
    from app.services.llm_client import get_llm
    print("✓ Import successful")
    
    llm = get_llm()
    print("✓ LLM initialized successfully")
    
    # Test a simple query
    response = llm("Explain attention mechanism in one sentence")
    print(f"✓ LLM response: {response}")
    
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()
