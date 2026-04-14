import asyncio
import os
from dotenv import load_dotenv
from app.tools.aggregator_tool import AggregatorTool
from app.models.mcp import MCPToolCall

# Load env vars
load_dotenv()

async def test_swarm():
    print("Initializing Aggregator Tool...")
    tool = AggregatorTool()
    
    query = "What is the latest version of Python and what are its key new features?"
    print(f"\nQuerying Swarm with: '{query}'")
    
    call = MCPToolCall(
        call_id="test-123",
        tool_name="aggregator_tool",
        query=query
    )
    
    response = await tool.run(call)
    
    print("\n--- Final Aggregated Response ---")
    print(response.result["answer"])
    
    print("\n--- Individual Sources ---")
    for src in response.result["sources"]:
        print(f"- {src.get('source')}: {len(src.get('content', ''))} chars")

if __name__ == "__main__":
    asyncio.run(test_swarm())
