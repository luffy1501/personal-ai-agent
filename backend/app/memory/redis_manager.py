
import redis
import json
import time
from typing import Optional, Any
from app.config import REDIS_HOST, REDIS_PORT, REDIS_DB

class SimpleMemoryClient:
    """
    In-memory fallback for Redis.
    Mimics basic Redis operations: get, set, delete (with optional TTL support ignored for simplicity or implemented).
    """
    def __init__(self):
        self._store = {}
        print("[REDIS_MANAGER] WARNING: Redis unavailable. Using in-memory fallback.")

    def get(self, key: str) -> Optional[str]:
        return self._store.get(key)

    def set(self, key: str, value: Any, ex: Optional[int] = None) -> bool:
        # We ignore TTL (ex) for this simple fallback, or we could implement expiry logic.
        # For a debug session/local run, infinite persistence (until restart) is fine.
        self._store[key] = value
        return True

    def delete(self, key: str) -> int:
        if key in self._store:
            del self._store[key]
            return 1
        return 0

    def keys(self, pattern: str = "*") -> list:
        # Simplified pattern matching (only supports '*' as wildcard at the end or full match)
        if pattern == "*":
            return list(self._store.keys())
        if pattern.endswith("*"):
            prefix = pattern[:-1]
            return [k for k in self._store.keys() if k.startswith(prefix)]
        return [k for k in self._store.keys() if k == pattern]

_redis_client = None

def get_redis_client():
    """
    Attempts to connect to Redis.
    Returns:
        redis.Redis client if successful,
        SimpleMemoryClient if connection fails.
    """
    global _redis_client
    if _redis_client:
        return _redis_client

    try:
        # Attempt connection with a short timeout
        client = redis.Redis(
            host=REDIS_HOST,
            port=REDIS_PORT,
            db=REDIS_DB,
            decode_responses=True,
            socket_connect_timeout=1,  # Fast fail
            socket_timeout=1  # Fast fail operations
        )
        print(f"[REDIS_MANAGER] Attempting to connect to {REDIS_HOST}:{REDIS_PORT}")
        client.ping() # Check connection
        print("[REDIS_MANAGER] Connected to Redis.")
        _redis_client = client
        return client
    except Exception as e:
        print(f"[REDIS_MANAGER] Redis connection failed: {e}")
        print("[REDIS_MANAGER] Using in-memory fallback.")
        _redis_client = SimpleMemoryClient()
        return _redis_client
