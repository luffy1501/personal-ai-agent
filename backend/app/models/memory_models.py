# backend/app/models/memory_models.py
from pydantic import BaseModel
from typing import List, Optional, Dict
from datetime import datetime


class ContextChunk(BaseModel):
    chunk_id: str
    text: str
    source: Optional[str] = None
    page: Optional[int] = None
    score: Optional[float] = None


class ThreadMessage(BaseModel):
    role: str  # "user" | "assistant"
    content: str
    timestamp: datetime


class ResearchState(BaseModel):
    facts: List[str] = []
    insights: List[str] = []
    open_questions: List[str] = []
    next_steps: List[str] = []
    last_updated: Optional[datetime] = None


class NotebookMeta(BaseModel):
    notebook_id: str
    name: str
    description: Optional[str] = None
    created_at: datetime
    tags: List[str] = []
    research_state: ResearchState = ResearchState()


