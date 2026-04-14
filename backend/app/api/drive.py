
from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse, RedirectResponse
from pydantic import BaseModel
from app.services.drive_service import DriveService
from app.services.ingest_service import process_and_index_document
import json
import os
import uuid
from pathlib import Path

router = APIRouter()
drive_service = DriveService()

# Path to store credentials locally for this personal agent
CREDENTIALS_FILE = Path("drive_credentials.json")
UPLOAD_DIR = "uploaded_files"

# Google Workspace native MIME types that cannot be downloaded as binary
GOOGLE_NATIVE_MIME_TYPES = {
    "application/vnd.google-apps.document",
    "application/vnd.google-apps.spreadsheet",
    "application/vnd.google-apps.presentation",
    "application/vnd.google-apps.form",
    "application/vnd.google-apps.drawing",
    "application/vnd.google-apps.site",
    "application/vnd.google-apps.script",
    "application/vnd.google-apps.shortcut",
}

#  Pydantic body model 
class SyncRequest(BaseModel):
    file_id: str
    filename: str
    mime_type: str = ""
    user_id: str = "user_default"
    notebook_id: str = ""


def save_credentials(credentials):
    """Saves credentials to a local file."""
    with open(CREDENTIALS_FILE, 'w') as f:
        f.write(credentials.to_json())


def load_credentials():
    """Loads credentials from the local file."""
    if not CREDENTIALS_FILE.exists():
        return None
    with open(CREDENTIALS_FILE, 'r') as f:
        return f.read()


@router.get("/auth")
async def auth():
    """Returns the Google OAuth URL."""
    try:
        auth_url = drive_service.get_auth_url()
        return {"auth_url": auth_url}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/callback")
async def callback(code: str):
    """Exchanges the authorization code for credentials."""
    try:
        credentials = drive_service.get_credentials_from_code(code)
        save_credentials(credentials)
        return RedirectResponse(url="http://localhost:5173/?drive_connected=true")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/files")
async def list_files(limit: int = 50):
    """Lists files from Google Drive."""
    credentials_json = load_credentials()
    if not credentials_json:
        raise HTTPException(status_code=401, detail="User not authenticated with Google Drive")

    try:
        files = drive_service.list_files(credentials_json, limit)
        # Annotate each file with whether it can be synced
        for f in files:
            f["syncable"] = f.get("mimeType", "") not in GOOGLE_NATIVE_MIME_TYPES and \
                            f.get("mimeType", "") != "application/vnd.google-apps.folder"
        return {"files": files}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/sync")
async def sync_file(body: SyncRequest):
    """
    Downloads a file from Google Drive, saves it per-user, and indexes it
    into the notebook's vector store so RAG can retrieve it.
    """
    credentials_json = load_credentials()
    if not credentials_json:
        raise HTTPException(status_code=401, detail="User not authenticated with Google Drive")

    # Block unsupported Google Workspace native types
    if body.mime_type in GOOGLE_NATIVE_MIME_TYPES:
        raise HTTPException(
            status_code=422,
            detail=(
                f"'{body.filename}' is a Google Workspace native file ({body.mime_type}) "
                "and cannot be downloaded directly. Export it as PDF from Drive first."
            )
        )

    if not body.notebook_id:
        raise HTTPException(
            status_code=400,
            detail="notebook_id is required. Please select a notebook before syncing."
        )

    try:
        # 1. Download file content from Drive
        file_content = drive_service.download_file(credentials_json, body.file_id)

        # 2. Save to per-user directory (matches how regular uploads work)
        user_dir = os.path.join(UPLOAD_DIR, body.user_id)
        os.makedirs(user_dir, exist_ok=True)

        # Prefix with a unique ID to avoid collisions
        file_prefix = str(uuid.uuid4())[:8]
        safe_name = body.filename.replace(" ", "_")
        file_path = os.path.join(user_dir, f"{file_prefix}_{safe_name}")

        with open(file_path, "wb") as f:
            f.write(file_content.read())

        print(f"[DRIVE_SYNC] Saved '{body.filename}' to {file_path}")

        # 3. Ingest into vector store (this is the key fix - was missing before)
        await process_and_index_document(file_path, body.notebook_id)

        return {
            "message": f"File '{body.filename}' synced and indexed successfully.",
            "path": file_path,
            "notebook_id": body.notebook_id,
            "user_id": body.user_id,
        }

    except HTTPException:
        raise
    except Exception as e:
        print(f"[DRIVE_SYNC] Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
