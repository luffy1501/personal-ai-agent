# agent/retrieval/retriever.py
"""
Context retriever with Redis-first strategy.

Priority:
  1. Redis chunk store (chunks:{notebook_id}) -- fast, no disk I/O
  2. FAISS vector store on disk              -- fallback if Redis has no chunks

For the Redis path we embed the query once, compute cosine similarity against
all stored chunk texts, and return the top-k matches.
"""

import os
from typing import List
from langchain_community.vectorstores import FAISS
from agent.ingestion.embedder import get_embeddings
from app.memory.chunk_store import get_chunks, get_chunk_count

VECTOR_DB_PATH = "./rag_data/vector_store"


def _cosine_similarity(vec_a: List[float], vec_b: List[float]) -> float:
    """Simple cosine similarity between two float lists."""
    dot = sum(a * b for a, b in zip(vec_a, vec_b))
    norm_a = sum(a * a for a in vec_a) ** 0.5
    norm_b = sum(b * b for b in vec_b) ** 0.5
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


class _FakeDoc:
    """Thin wrapper so Redis results look like LangChain Documents."""
    def __init__(self, page_content: str, metadata: dict):
        self.page_content = page_content
        self.metadata = metadata


def _retrieve_from_redis(query: str, notebook_id: str, top_k: int) -> List[_FakeDoc]:
    """
    Embed query, score against all Redis chunks for the notebook,
    and return top_k ranked results as fake LangChain Documents.
    """
    chunks = get_chunks(notebook_id)
    if not chunks:
        return []

    embeddings = get_embeddings()

    # Embed query
    query_vec = embeddings.embed_query(query)

    # Score each chunk
    scored = []
    for chunk in chunks:
        text = chunk.get("text", "")
        if not text:
            continue
        try:
            chunk_vec = embeddings.embed_query(text)
            score = _cosine_similarity(query_vec, chunk_vec)
            scored.append((score, chunk))
        except Exception:
            continue

    # Sort descending and return top_k
    scored.sort(key=lambda x: x[0], reverse=True)
    top = scored[:top_k]

    print(
        f"[RETRIEVER] Redis path: scored {len(scored)} chunks, "
        f"returning top {len(top)} for notebook_id={notebook_id}"
    )

    return [
        _FakeDoc(
            page_content=item["text"],
            metadata=item.get("metadata", {})
        )
        for _, item in top
    ]


def retrieve_context(
    query: str,
    notebook_id: str,
    top_k: int = 5
):
    """
    Retrieves semantically relevant context units scoped to a specific notebook.

    Strategy:
      - If Redis has chunks for this notebook -> score & return top-k from Redis.
      - Otherwise -> fall back to FAISS similarity search.
    """
    # 1. Redis-first path
    redis_count = get_chunk_count(notebook_id)
    print(f"[RETRIEVER] notebook_id='{notebook_id}' -> {redis_count} chunks in Redis")

    if redis_count > 0:
        print(f"[RETRIEVER] Using Redis chunk store (notebook_id={notebook_id})")
        return _retrieve_from_redis(query, notebook_id, top_k)

    # 2. FAISS fallback
    print(f"[RETRIEVER] Redis empty for notebook '{notebook_id}', falling back to FAISS")

    embeddings = get_embeddings()

    if not os.path.exists(VECTOR_DB_PATH):
        print("[RETRIEVER] FAISS vector store not found on disk either.")
        return []

    vectorstore = FAISS.load_local(
        VECTOR_DB_PATH,
        embeddings,
        allow_dangerous_deserialization=True
    )

    all_results = vectorstore.similarity_search(query, k=top_k * 4)
    results = [
        doc for doc in all_results
        if doc.metadata.get("notebook_id") == notebook_id
    ][:top_k]

    print(
        f"[RETRIEVER] FAISS: found {len(results)}/{len(all_results)} "
        f"chunks for notebook_id={notebook_id}"
    )
    return results
