# backend/app/tools/real_llm.py

from app.tools.interface import BaseTool
from app.models.mcp import MCPToolCall
from app.services.llm_client import get_llm


class RealLLMTool(BaseTool):
    """
    MCP-compatible real LLM tool using Groq.
    """
    name = "real_llm"

    async def run(self, call: MCPToolCall):
        if not call.query:
            return {
                "error": "Query/prompt is required for LLM generation"
            }

        llm = get_llm()

        try:
            response = llm(call.query)
        except Exception as e:
            return {
                "error": f"LLM invocation failed: {str(e)}"
            }

        return {
            "answer": response
        }
