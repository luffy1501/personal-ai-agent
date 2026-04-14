# backend/app/api/ingest.py
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
import uuid, traceback

from app.services.ingest_service import save_uploaded_file, process_and_index_document

router = APIRouter(prefix="/ingest", tags=["Ingestion"])

ALLOWED_EXTENSIONS = {"pdf", "docx", "txt"}


@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    user_id: str = Form(...),
    notebook_id: str = Form(...),
    session_id: str = Form(...),
):
    # 1. Basic filename validation
    if not file.filename or "." not in file.filename:
        raise HTTPException(status_code=400, detail="Invalid filename")

    ext = file.filename.rsplit(".", 1)[-1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {ext}"
        )

    # 2. Save file to disk
    file_id = str(uuid.uuid4())
    file_path = await save_uploaded_file(
        file=file,
        file_id=file_id,
        user_id=user_id
    )

    # 3. Trigger Ingestion (Vectorization + Redis chunk store)
    ingest_error = None
    try:
        await process_and_index_document(file_path, notebook_id)
        status = "ingested"
    except Exception as e:
        ingest_error = f"{type(e).__name__}: {e}"
        tb = traceback.format_exc()
        print(f"[INGEST] ERROR: {ingest_error}")
        print(f"[INGEST] TRACEBACK:\n{tb}")
        status = "uploaded_but_failed_ingestion"

    # 4. Return result (include error detail so caller can diagnose)
    return {
        "status": status,
        "file_id": file_id,
        "filename": file.filename,
        "user_id": user_id,
        "notebook_id": notebook_id,
        "session_id": session_id,
        "storage_path": file_path,
        "next_step": "ready_for_rag",
        "ingest_error": ingest_error,
    }
