"""
Minimal upload test that captures the actual ingestion error from the server.
"""
import sys, io, os, requests, json, time

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

BASE = "http://localhost:8001"
NB = "debug-notebook-001"

# Create minimal test doc
DOC = "test_mini.txt"
with open(DOC, "w") as f:
    f.write("Machine learning has three types: supervised, unsupervised, and reinforcement learning.\n")
    f.write("Deep learning uses neural networks with many layers.\n")
    f.write("GPT and BERT are large language models.\n")

print("Uploading...")
with open(DOC, "rb") as f:
    resp = requests.post(
        f"{BASE}/ingest/upload",
        files={"file": ("test_mini.txt", f, "text/plain")},
        data={"user_id": "u1", "notebook_id": NB, "session_id": "s1"},
        timeout=60
    )

print(f"HTTP {resp.status_code}")
try:
    print(json.dumps(resp.json(), indent=2))
except Exception:
    print(resp.text)

os.remove(DOC)
