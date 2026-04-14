# backend/agent/retrieval/web_search_tool.py
from datetime import datetime
from app.models.mcp import MCPToolResponse, MCPStatus
from duckduckgo_search import DDGS

async def web_search_tool(call):
    """
    MCP-compatible Web Search Tool.
    Retrieves public web snippets using duckduckgo_search directly.
    """

    if not call.query:
        return MCPToolResponse(
            call_id=call.call_id,
            tool_name="web_search_tool",
            status=MCPStatus.ERROR,
            error="Query is required for web search"
        )

    print(f"[WEB_SEARCH] Searching for: {call.query}")
    results = []
    
    try:
        # Try direct API
        with DDGS() as ddgs:
            # Attempt 1: Text search (default)
            api_results = list(ddgs.text(call.query, max_results=5))
            if api_results:
                results = api_results
            else:
                # Attempt 2: Lite backend (HTML) - often bypasses rate limits
                print("[WEB_SEARCH] Default failed, trying 'lite' backend...")
                api_results = list(ddgs.text(call.query, max_results=5, backend="lite"))
                results = api_results

    except Exception as e:
        print(f"[WEB_SEARCH] Error: {e}")
        return MCPToolResponse(
            call_id=call.call_id,
            tool_name="web_search_tool",
            status=MCPStatus.ERROR,
            error=str(e)
        )

    context_chunks = []
    for idx, res in enumerate(results):
        # DDGS returns dicts with 'title', 'href', 'body'
        body = res.get("body", "")
        if body:
            context_chunks.append({
                "text": body,
                "metadata": {
                    "source_type": "web",
                    "source_name": "DuckDuckGo",
                    "title": res.get("title", "Unknown"),
                    "url": res.get("href", ""),
                    "query": call.query,
                    "rank": idx + 1,
                    "ingested_at": datetime.utcnow().isoformat()
                }
            })

    if not context_chunks:
        print("[WEB_SEARCH] No results found.")

    return MCPToolResponse(
        call_id=call.call_id,
        tool_name="web_search_tool",
        status=MCPStatus.OK,
        result=context_chunks,
        created_at=datetime.utcnow()
    )

# Export for Aggregator Tool usage
def search_direct(query: str, max_results=5):
    """Synchronous helper for Aggregator"""
    results = []
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))
            if not results:
                 results = list(ddgs.text(query, max_results=max_results, backend="lite"))
            
            # Format as text
            return "\n\n".join([f"Title: {r.get('title')}\nURL: {r.get('href')}\nContent: {r.get('body')}" for r in results])
    except Exception as e:
        return f"Search failed: {e}"

