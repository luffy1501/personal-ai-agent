import json
from datetime import datetime
from typing import List, Dict
from app.memory.redis_manager import get_redis_client

# Redis client
r = get_redis_client()

CHAT_KEY = "chat:{session_id}"


def append_message(session_id: str, role: str, content: str) -> None:
    """
    Append a single message to chat memory.
    """
    key = CHAT_KEY.format(session_id=session_id)

    raw = r.get(key)
    if raw:
        data = json.loads(raw)
    else:
        data = {
            "session_id": session_id,
            "messages": []
        }

    data["messages"].append({
        "role": role,
        "content": content
    })
    data["last_updated"] = datetime.utcnow().isoformat()

    # 24h TTL (standard)
    r.set(key, json.dumps(data), ex=86400)

    print(
        f"[CHAT_STORE] Stored message | "
        f"session={session_id} role={role}"
    )


def store_summary(session_id: str, summary: str) -> None:
    """
    Update the running summary state.
    """
    key = CHAT_KEY.format(session_id=session_id)
    
    raw = r.get(key)
    if raw:
        data = json.loads(raw)
    else:
        data = {"session_id": session_id, "messages": []}
    
    data["summary"] = summary
    data["last_updated"] = datetime.utcnow().isoformat()
    
    # 24h TTL
    r.set(key, json.dumps(data), ex=86400)
    print(f"[CHAT_STORE] Updated summary for session={session_id}")


def get_chat_messages(session_id: str) -> List[Dict]:
    """
    Fetch chat messages for planner / LLM.
    """
    key = CHAT_KEY.format(session_id=session_id)

    raw = r.get(key)
    if not raw:
        return []

    data = json.loads(raw)
    return data.get("messages", [])


def get_summary(session_id: str) -> str:
    """
    Fetch current summary.
    """
    key = CHAT_KEY.format(session_id=session_id)
    raw = r.get(key)
    if not raw:
        return ""
    return json.loads(raw).get("summary", "")


def clear_chat(session_id: str) -> None:
    """
    Clear chat memory for a session.
    """
    r.delete(CHAT_KEY.format(session_id=session_id))
