# agent/ingestion/splitter.py
from langchain_text_splitters import RecursiveCharacterTextSplitter
from datetime import datetime


def split_into_context_units(
    documents,
    notebook_id: str,
    source_type: str,
    source_name: str,
    source_path: str
):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150
    )

    chunks = []

    for doc in documents:
        split_docs = splitter.create_documents([doc.page_content])

        for d in split_docs:
            d.metadata = {
                "notebook_id": notebook_id,
                "source_type": source_type,
                "source_name": source_name,
                "source_path": source_path,
                "page": doc.metadata.get("page"),
                "ingested_at": datetime.utcnow().isoformat()
            }
            chunks.append(d)

    return chunks
