# (API routes for executing tools)
# backend/app/api/mcp.py
from fastapi import APIRouter, HTTPException
from app.models.mcp import MCPToolCall, MCPToolResponse
from app.services.tool_dispatcher import dispatch_tool

router = APIRouter()

@router.post("/execute", response_model=MCPToolResponse)
async def execute_tool(call: MCPToolCall):
    try:
        return await dispatch_tool(call)
    except KeyError:
        raise HTTPException(status_code=404, detail="Tool not found")
