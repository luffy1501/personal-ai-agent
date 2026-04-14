# app/memory/chunk_store.py
"""
Persistent Redis-backed chunk store.

Chunks are stored under:
    chunks:{notebook_id}   ->  JSON list of {"text": ..., "metadata": {...}}

TTL: 7 days (604800 seconds).
Falls back transparently to the in-memory SimpleMemoryClient if Redis is down.
"""

import json
from typing import List, Dict, Any
from app.memory.redis_manager import get_redis_client

_r = get_redis_client()

CHUNK_KEY_PREFIX = "chunks:"
CHUNK_TTL_SECONDS = 604800  # 7 days


def _key(notebook_id: str) -> str:
    return f"{CHUNK_KEY_PREFIX}{notebook_id}"


def store_chunks(notebook_id: str, chunks: List[Dict[str, Any]]) -> int:
    """
    Append a list of chunk dicts to Redis for the given notebook.

    Each chunk must be a dict with at least a 'text' key and optional 'metadata'.
    Returns total number of chunks now stored for this notebook.
    """
    key = _key(notebook_id)

    existing = get_chunks(notebook_id)
    merged = existing + chunks

    _r.set(key, json.dumps(merged), ex=CHUNK_TTL_SECONDS)

    total = len(merged)
    print(
        f"[CHUNK_STORE] Stored {len(chunks)} new chunks for notebook '{notebook_id}'. "
        f"Total: {total}"
    )
    return total


def get_chunks(notebook_id: str) -> List[Dict[str, Any]]:
    """
    Return all stored chunks for a notebook (may be empty list).
    """
    key = _key(notebook_id)
    raw = _r.get(key)
    if not raw:
        return []
    try:
        return json.loads(raw)
    except Exception as e:
        print(f"[CHUNK_STORE] WARNING: Failed to deserialize chunks for '{notebook_id}': {e}")
        return []


def get_chunk_count(notebook_id: str) -> int:
    """Return how many chunks are stored for a notebook."""
    return len(get_chunks(notebook_id))


def clear_chunks(notebook_id: str):
    """Remove all chunks for a notebook from Redis."""
    _r.delete(_key(notebook_id))
    print(f"[CHUNK_STORE] Cleared chunks for notebook '{notebook_id}'")


def get_chunks_preview(notebook_id: str, n: int = 3) -> List[Dict[str, Any]]:
    """Return first n chunks for debugging / status APIs."""
    return get_chunks(notebook_id)[:n]
