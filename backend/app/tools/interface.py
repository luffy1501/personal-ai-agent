# backend/app/tools/interface.py
from abc import ABC, abstractmethod
from typing import Any
from app.models.mcp import MCPToolCall

class BaseTool(ABC):
    name: str

    @abstractmethod
    async def run(self, call: MCPToolCall) -> Any:
        """
        Execute the tool and return tool-specific data.
        The dispatcher will wrap this into MCPToolResponse.
        """
        pass
