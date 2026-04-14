# agent/ingestion/ingest.py
from loader import load_document
from splitter import split_into_context_units
from embedder import get_embeddings
from vectorstore import get_vectorstore, save_vectorstore
from pathlib import Path


def ingest_file(
    file_path: str,
    notebook_id: str,
    source_type: str = "research_paper"
):
    """
    Ingests a file into the vector store as
    structure-agnostic context units.
    """

    docs = load_document(file_path)

    source_name = Path(file_path).stem

    context_units = split_into_context_units(
        documents=docs,
        notebook_id=notebook_id,
        source_type=source_type,
        source_name=source_name,
        source_path=file_path
    )

    embeddings = get_embeddings()
    vectorstore = get_vectorstore(embeddings)

    vectorstore.add_documents(context_units)
    save_vectorstore(vectorstore)

    return {
        "status": "ingested",
        "notebook_id": notebook_id,
        "source_name": source_name,
        "context_units_added": len(context_units)
    }
