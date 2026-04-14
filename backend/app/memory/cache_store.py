# # backend/app/memory/cache_store.py
# from typing import Dict, List
# from app.models.memory_models import ContextChunk

# # In-memory cache (later -> Redis)
# _CONTEXT_CACHE: Dict[str, List[ContextChunk]] = {}


# def store_context(session_id: str, chunks: List[ContextChunk]):
#     existing = _CONTEXT_CACHE.get(session_id, [])
#     _CONTEXT_CACHE[session_id] = existing + chunks


# def get_context(session_id: str) -> List[ContextChunk]:
#     return _CONTEXT_CACHE.get(session_id, [])


# def clear_context(session_id: str):
#     _CONTEXT_CACHE.pop(session_id, None)

import json
from typing import List
from app.models.memory_models import ContextChunk
from app.memory.redis_manager import get_redis_client

r = get_redis_client()

CONTEXT_KEY = "context:{session_id}"


def store_context(session_id: str, chunks: List[ContextChunk]):
    key = CONTEXT_KEY.format(session_id=session_id)
    
    print(f"[CACHE_STORE] Storing context for session: {session_id}")
    print(f"[CACHE_STORE] Redis key: {key}")
    print(f"[CACHE_STORE] Number of chunks to store: {len(chunks)}")

    existing = get_context(session_id)
    print(f"[CACHE_STORE] Existing chunks in Redis: {len(existing)}")
    
    merged = existing + chunks
    print(f"[CACHE_STORE] Total chunks after merge: {len(merged)}")

    serialized = [c.dict() for c in merged]
    print(f"[CACHE_STORE] Serialized data sample: {serialized[0] if serialized else 'empty'}")
    
    r.set(key, json.dumps(serialized), ex=3600)  # 1 hour TTL
    print(f"[CACHE_STORE] OK Data written to Redis with 1h TTL")
    
    # Verify write
    verify = r.get(key)
    print(f"[CACHE_STORE] Verification read: {len(verify) if verify else 0} bytes")


def get_context(session_id: str) -> List[ContextChunk]:
    key = CONTEXT_KEY.format(session_id=session_id)
    print(f"[CACHE_STORE] Getting context for session: {session_id}")
    print(f"[CACHE_STORE] Redis key: {key}")
    
    data = r.get(key)
    print(f"[CACHE_STORE] Retrieved data: {data[:200] if data else 'None'}...")

    if not data:
        print(f"[CACHE_STORE] No data found in Redis")
        return []

    parsed = [ContextChunk(**c) for c in json.loads(data)]
    print(f"[CACHE_STORE] Parsed {len(parsed)} chunks from Redis")
    return parsed


def clear_context(session_id: str):
    r.delete(CONTEXT_KEY.format(session_id=session_id))
