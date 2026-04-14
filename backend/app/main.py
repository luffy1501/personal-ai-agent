# backend/app/main.py

from dotenv import load_dotenv
import os
import sys
import io

# Force UTF-8 for stdout/stderr on Windows to avoid UnicodeEncodeError
if sys.platform.startswith('win'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Load environment variables FIRST
load_dotenv()
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import query, mcp, drive
from app.api import memory
from app.api import ingest
from app.api import auth

app = FastAPI(title="Personal AI Research Agent")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(query.router, prefix="/query", tags=["Query"])
app.include_router(mcp.router, prefix="/mcp", tags=["MCP"])
app.include_router(drive.router, prefix="/drive", tags=["Drive"])
app.include_router(memory.router)
app.include_router(ingest.router)


from fastapi.responses import JSONResponse
import traceback

@app.exception_handler(Exception)
async def debug_exception_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={"message": "Internal Server Error", "traceback": traceback.format_exc()}
    )

@app.get("/health")
def health_check():
    return {"status": "ok"}
