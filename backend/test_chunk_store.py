"""
Smoke test for app/memory/chunk_store.py
Run from the backend directory:
    .\\venv\\Scripts\\python.exe /tmp/test_chunk_store.py
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# We need to be in the backend directory for imports to work
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from app.memory.chunk_store import (
    store_chunks,
    get_chunks,
    get_chunk_count,
    clear_chunks,
    get_chunks_preview
)

NB_ID = "_test_notebook_smoke_"

print("=" * 60)
print("CHUNK STORE SMOKE TEST")
print("=" * 60)

# 1. Clear any existing test data
clear_chunks(NB_ID)
count = get_chunk_count(NB_ID)
print(f"\n[1] After clear: count = {count}")
assert count == 0, "Expected 0 after clear"

# 2. Store first batch
batch1 = [
    {"text": "The quick brown fox jumps over the lazy dog.", "metadata": {"source": "test.txt", "page": 1}},
    {"text": "Machine learning is a branch of artificial intelligence.", "metadata": {"source": "test.txt", "page": 2}},
]
total = store_chunks(NB_ID, batch1)
print(f"[2] After storing 2 chunks: total = {total}")
assert total == 2

# 3. Store second batch (should accumulate)
batch2 = [
    {"text": "Redis is an in-memory data store used for caching.", "metadata": {"source": "notes.pdf", "page": 1}},
]
total = store_chunks(NB_ID, batch2)
print(f"[3] After storing 1 more chunk: total = {total}")
assert total == 3

# 4. Get all chunks
chunks = get_chunks(NB_ID)
print(f"[4] get_chunks returned {len(chunks)} chunks")
assert len(chunks) == 3

# 5. Preview
preview = get_chunks_preview(NB_ID, n=2)
print(f"[5] Preview (first 2):")
for p in preview:
    print(f"    text[:50]: {p['text'][:50]}")
assert len(preview) == 2

# 6. Cleanup
clear_chunks(NB_ID)
assert get_chunk_count(NB_ID) == 0
print(f"[6] Cleanup OK — count back to 0")

print("\n" + "=" * 60)
print("✅ ALL TESTS PASSED")
print("=" * 60)
