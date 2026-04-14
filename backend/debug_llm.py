import sys
import os

print("Script started", flush=True)

# Add backend to path
sys.path.insert(0, os.getcwd())
print(f"CWD: {os.getcwd()}", flush=True)

try:
    print("Importing get_llm...", flush=True)
    from app.services.llm_client import get_llm
    print("Import successful", flush=True)
    
    print("Initializing LLM...", flush=True)
    llm = get_llm()
    print("LLM initialized successfully", flush=True)
    
except Exception as e:
    print(f"Error: {e}", flush=True)
    import traceback
    traceback.print_exc()
