# backend/app/services/ingest_service.py
import os
from fastapi import UploadFile
from langchain_community.document_loaders import PyPDFLoader, TextLoader, Docx2txtLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from agent.ingestion.vectorstore import get_vectorstore, save_vectorstore
from agent.ingestion.embedder import get_embeddings
from app.memory.chunk_store import store_chunks

UPLOAD_DIR = "uploaded_files"
VECTOR_DB_PATH = "./rag_data/vector_store"


async def save_uploaded_file(
    file: UploadFile,
    file_id: str,
    user_id: str
) -> str:
    """
    Save uploaded file to disk.
    """
    user_dir = os.path.join(UPLOAD_DIR, user_id)
    os.makedirs(user_dir, exist_ok=True)

    file_path = os.path.join(user_dir, f"{file_id}_{file.filename}")

    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)

    return file_path


async def process_and_index_document(
    file_path: str,
    notebook_id: str
):
    """
    Load, split, and index document into FAISS and Redis chunk store.
    Raises on failure so callers get a visible error.
    """
    print(f"[INGEST] Processing '{file_path}' for notebook '{notebook_id}'...")

    # 1. Load Document
    ext = file_path.rsplit(".", 1)[-1].lower()
    if ext == "pdf":
        loader = PyPDFLoader(file_path)
    elif ext == "txt":
        loader = TextLoader(file_path)
    elif ext == "docx":
        loader = Docx2txtLoader(file_path)
    else:
        print(f"[INGEST] Unsupported file type: {ext}")
        return

    docs = loader.load()

    # 2. Add Metadata
    for doc in docs:
        doc.metadata["notebook_id"] = notebook_id
        doc.metadata["source"] = os.path.basename(file_path)

    # 3. Split Text
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )
    splits = text_splitter.split_documents(docs)

    if not splits:
        print("[INGEST] No text found in document.")
        return

    print(f"[INGEST] Created {len(splits)} chunks.")

    # 4. Embed & Index into FAISS
    try:
        embeddings = get_embeddings()
        from langchain_community.vectorstores import FAISS

        existing = get_vectorstore(embeddings)
        if existing is not None:
            existing.add_documents(splits)
            vectorstore = existing
            print("[INGEST] Added to existing FAISS index.")
        else:
            vectorstore = FAISS.from_documents(splits, embeddings)
            print("[INGEST] Created new FAISS index.")

        save_vectorstore(vectorstore)
        print(f"[INGEST] OK: Indexed {len(splits)} chunks -> {VECTOR_DB_PATH}")

        # 5. Also store chunks in Redis (notebook-keyed, for fast retrieval)
        redis_chunks = [
            {
                "text": doc.page_content,
                "metadata": {
                    "notebook_id": doc.metadata.get("notebook_id", notebook_id),
                    "source": doc.metadata.get("source", os.path.basename(file_path)),
                    "page": doc.metadata.get("page"),
                }
            }
            for doc in splits
        ]
        total = store_chunks(notebook_id, redis_chunks)
        print(f"[INGEST] OK: Redis chunk store: {total} total chunks for notebook '{notebook_id}'")

    except Exception as e:
        print(f"[INGEST] ERROR: Vectorization failed: {e}")
        if "401" in str(e) or "api_key" in str(e).lower():
            print("[INGEST] WARNING: Check HUGGINGFACEHUB_API_TOKEN in .env")
        raise  # Re-raise so upload endpoint returns a proper 500
