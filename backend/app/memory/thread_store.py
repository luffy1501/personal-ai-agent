# # backend/app/memory/thread_store.py
# from typing import Dict, List
# from datetime import datetime
# from app.models.memory_models import ThreadMessage

# _THREAD_MEMORY: Dict[str, List[ThreadMessage]] = {}


# def append_message(session_id: str, role: str, content: str):
#     msg = ThreadMessage(
#         role=role,
#         content=content,
#         timestamp=datetime.utcnow()
#     )
#     _THREAD_MEMORY.setdefault(session_id, []).append(msg)


# def get_thread(session_id: str) -> List[ThreadMessage]:
#     return _THREAD_MEMORY.get(session_id, [])


# def clear_thread(session_id: str):
#     _THREAD_MEMORY.pop(session_id, None)


import json
from typing import List
from datetime import datetime
from app.models.memory_models import ThreadMessage
from app.memory.redis_manager import get_redis_client

r = get_redis_client()

THREAD_KEY = "thread:{session_id}"


def append_message(session_id: str, role: str, content: str):
    key = THREAD_KEY.format(session_id=session_id)

    message = ThreadMessage(
        role=role,
        content=content,
        timestamp=datetime.utcnow()
    )

    existing = get_thread(session_id)
    existing.append(message)

    # Serialize and set with 7-day TTL
    r.set(key, json.dumps([m.model_dump(mode='json') for m in existing]), ex=604800)


def get_thread(session_id: str) -> List[ThreadMessage]:
    key = THREAD_KEY.format(session_id=session_id)
    data = r.get(key)

    if not data:
        return []

    return [ThreadMessage.model_validate(m) for m in json.loads(data)]


def get_thread_count(session_id: str) -> int:
    """Return number of messages in thread."""
    return len(get_thread(session_id))


def prune_thread(session_id: str, keep_last_n: int = 2):
    """Keep only the last N messages."""
    messages = get_thread(session_id)
    if len(messages) <= keep_last_n:
        return

    pruned = messages[-keep_last_n:]
    key = THREAD_KEY.format(session_id=session_id)
    r.set(key, json.dumps([m.model_dump(mode='json') for m in pruned]), ex=604800)


def clear_thread(session_id: str):
    r.delete(THREAD_KEY.format(session_id=session_id))
