# agent/ingestion/embedder.py
from langchain_community.embeddings import HuggingFaceEmbeddings


def get_embeddings():
    """
    Local sentence-transformer embeddings  no API key required, runs fully offline.
    Model is downloaded once (~90 MB) and cached at ~/.cache/huggingface/.
    """
    return HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True}
    )
