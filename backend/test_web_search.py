from app.tools.registry import TOOL_REGISTRY
from app.models.mcp import MCPToolCall
import asyncio

async def test_web():
    tool = TOOL_REGISTRY["web_search_tool"]
    call = MCPToolCall(call_id="1", tool_name="web_search_tool", query="latest python version")
    response = await tool(call) 
    print(response)

if __name__ == "__main__":
    asyncio.run(test_web())
