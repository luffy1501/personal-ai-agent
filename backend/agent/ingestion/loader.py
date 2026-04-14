# agent/ingestion/loader.py
from langchain_community.document_loaders import PyPDFLoader
from pathlib import Path


def load_document(file_path: str):
    ext = Path(file_path).suffix.lower()

    if ext == ".pdf":
        loader = PyPDFLoader(file_path)
        return loader.load()

    raise ValueError(f"Unsupported file type: {ext}")
