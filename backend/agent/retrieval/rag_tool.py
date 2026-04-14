# agent/retrieval/rag_tool.py

from agent.retrieval.retriever import retrieve_context
from app.memory.chunk_store import get_chunk_count


async def rag_tool(call):
    """
    RAG retrieval tool.
    MUST return a list of context chunk dicts.
    Dispatcher handles storage & MCP wrapping.
    """
    print("[RAG_TOOL] options received:", call.options)

    if not call.query or not call.session_id:
        print("[RAG_TOOL] WARNING: Missing query or session_id -- returning empty.")
        return []

    notebook_id = call.options.get("notebook_id")
    if not notebook_id:
        print("[RAG_TOOL] WARNING: No notebook_id in options -- returning empty.")
        return []

    # Check how many chunks are available in Redis for this notebook
    count = get_chunk_count(notebook_id)
    redis_status = "OK" if count > 0 else "EMPTY (will fall back to FAISS)"
    print(
        f"[RAG_TOOL] notebook_id='{notebook_id}' has {count} chunks in Redis [{redis_status}]"
    )

    # Retrieve context (Redis-first, FAISS fallback)
    docs = retrieve_context(
        query=call.query,
        notebook_id=notebook_id
    )

    print(f"[RAG_TOOL] Retrieved {len(docs)} context docs for query: '{call.query[:80]}'")

    # CRITICAL: return a LIST
    return [
        {
            "text": d.page_content,
            "metadata": d.metadata
        }
        for d in docs
    ]
