# agent/ingestion/vectorstore.py
import os
from langchain_community.vectorstores import FAISS

VECTOR_DB_PATH = "./rag_data/vector_store"


def get_vectorstore(embeddings):
    """
    Load existing FAISS vectorstore from disk, or return None if it doesn't exist.
    NEVER create from empty texts - that causes IndexError in FAISS.
    The caller (ingest_service) handles the None case by creating a fresh index
    from the first batch of real documents.
    """
    if os.path.exists(VECTOR_DB_PATH):
        try:
            return FAISS.load_local(
                VECTOR_DB_PATH,
                embeddings,
                allow_dangerous_deserialization=True
            )
        except Exception as e:
            print(f"[VECTORSTORE] WARNING: Could not load existing index: {e}. Will create fresh.")
            return None
    return None  # Caller creates fresh index from real docs


def save_vectorstore(vs):
    os.makedirs(VECTOR_DB_PATH, exist_ok=True)
    vs.save_local(VECTOR_DB_PATH)
