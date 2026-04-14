# (Your MCP Pydantic models)
# backend/app/models/mcp.py
from datetime import datetime
from typing import Any, Dict, List, Optional
from enum import Enum
from pydantic import BaseModel, Field, HttpUrl, constr


class MCPStatus(str, Enum):
    OK = "ok"
    ERROR = "error"
    PARTIAL = "partial"


class ContextItem(BaseModel):
    id: Optional[str] = Field(None)
    text: str = Field(...)
    source: Optional[str] = Field(None)
    url: Optional[HttpUrl] = None
    page: Optional[int] = None
    timestamp: Optional[datetime] = None
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)


class Citation(BaseModel):
    source_id: Optional[str] = None
    url: Optional[HttpUrl] = None
    label: Optional[str] = None
    score: Optional[float] = None


class MCPToolCall(BaseModel):
    call_id: str = Field(..., min_length=1)
    tool_name: str = Field(..., min_length=1)
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    query: Optional[str] = None
    args: Optional[Dict[str, Any]] = Field(default_factory=dict)
    context: Optional[List[ContextItem]] = Field(default_factory=list)
    options: Optional[Dict[str, Any]] = Field(default_factory=dict)
    provenance: Optional[Dict[str, Any]] = Field(default_factory=dict)
    created_at: Optional[datetime] = None


class MCPToolResponse(BaseModel):
    call_id: str = Field(...,min_length=1)
    tool_name: str = Field(..., min_length=1)
    status: MCPStatus
    result: Optional[Any] = None
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)
    citations: Optional[List[Citation]] = Field(default_factory=list)
    error: Optional[str] = None
    created_at: Optional[datetime] = None
