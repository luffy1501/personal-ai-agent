# backend/app/tools/mock_llm.py
from app.tools.interface import BaseTool
from app.models.mcp import MCPToolCall
from typing import Dict, Any

class MockLLMTool(BaseTool):
    name = "mock_llm"

    async def run(self, call: MCPToolCall) -> Dict[str, Any]:
        return {
            "answer": f"[MOCK RESPONSE] You asked: '{call.query}'. This is a placeholder LLM reply.",
            "next_steps": [
                "Review related sections in your notebook",
                "Search for foundational papers",
                "Derive examples step-by-step"
            ]
        }
