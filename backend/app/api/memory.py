# backend/app/api/memory.py
from fastapi import APIRouter
from typing import List
from app.memory.cache_store import get_context
from app.memory.thread_store import get_thread
from app.memory.notebook_store import create_notebook, list_notebooks
from app.models.memory_models import ContextChunk, ThreadMessage, NotebookMeta

router = APIRouter(prefix="/memory", tags=["Memory"])


@router.get("/context/{session_id}", response_model=List[ContextChunk])
def fetch_context(session_id: str):
    return get_context(session_id)


@router.get("/thread/{session_id}", response_model=List[ThreadMessage])
def fetch_thread(session_id: str):
    return get_thread(session_id)


@router.post("/notebook", response_model=NotebookMeta)
def create_notebook_api(notebook_id: str, name: str, description: str = ""):
    return create_notebook(notebook_id, name, description)


@router.get("/notebook", response_model=List[NotebookMeta])
def list_notebooks_api():
    return list_notebooks()


from app.memory.cache_store import store_context
from app.models.memory_models import ContextChunk
from app.memory.chunk_store import get_chunk_count, get_chunks_preview, get_chunks

@router.post("/context/{session_id}")
def add_context(session_id: str, chunk: ContextChunk):
    """
    DEV-ONLY:
    Manually insert context into Context Cache for testing.
    This will be removed once RAG pipeline is integrated.
    """
    store_context(session_id, [chunk])
    return {"status": "context added"}


@router.get("/chunks")
def check_chunks(notebook_id: str):
    """
    Returns how many document chunks are stored in Redis for a notebook,
    plus a preview of the first 3 chunks.

    Use this to verify that uploaded / synced files have been converted to chunks.

    Example:
        GET /memory/chunks?notebook_id=my-notebook-id
    """
    count = get_chunk_count(notebook_id)
    preview = get_chunks_preview(notebook_id, n=3)
    return {
        "notebook_id": notebook_id,
        "chunk_count": count,
        "chunks_preview": [
            {
                "text": c.get("text", "")[:200],   # first 200 chars
                "metadata": c.get("metadata", {})
            }
            for c in preview
        ]
    }


@router.get("/chunks/all")
def get_all_chunks(notebook_id: str):
    """
    Returns ALL stored chunks for a notebook (use for debugging / LLM direct access).
    """
    chunks = get_chunks(notebook_id)
    return {
        "notebook_id": notebook_id,
        "chunk_count": len(chunks),
        "chunks": chunks
    }


# from fastapi import APIRouter, Depends
# from app.main import limiter
# from slowapi.util import get_remote_address
# from typing import List

# from app.memory.cache_store import get_context, store_context
# from app.memory.thread_store import get_thread
# from app.memory.notebook_store import create_notebook, list_notebooks
# from app.models.memory_models import ContextChunk, ThreadMessage, NotebookMeta

# router = APIRouter(prefix="/memory", tags=["Memory"])
# # limiter = Limiter(key_func=get_remote_address)


# @router.get("/context/{session_id}",
#             response_model=List[ContextChunk],
#             dependencies=[Depends(limiter.limit("30/minute"))])
# def fetch_context(session_id: str):
#     return get_context(session_id)


# @router.get("/thread/{session_id}",
#             response_model=List[ThreadMessage],
#             dependencies=[Depends(limiter.limit("30/minute"))])
# def fetch_thread(session_id: str):
#     return get_thread(session_id)


# @router.post("/notebook",
#              response_model=NotebookMeta,
#              dependencies=[Depends(limiter.limit("10/minute"))])
# def create_notebook_api(notebook_id: str, name: str, description: str = ""):
#     return create_notebook(notebook_id, name, description)


# @router.get("/notebook",
#             response_model=List[NotebookMeta],
#             dependencies=[Depends(limiter.limit("20/minute"))])
# def list_notebooks_api():
#     return list_notebooks()


# # DEV ONLY
# @router.post("/context/{session_id}",
#              dependencies=[Depends(limiter.limit("5/minute"))])
# def add_context(session_id: str, chunk: ContextChunk):
#     store_context(session_id, [chunk])
#     return {"status": "context added"}
