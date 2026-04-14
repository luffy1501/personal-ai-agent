# backend/app/tools/registry.py

from app.tools.real_llm import RealLLMTool
from agent.retrieval.rag_tool import rag_tool  # REAL RAG TOOL
from app.tools.summarizer import SummarizerTool
from agent.retrieval.web_search_tool import web_search_tool
from app.tools.aggregator_tool import AggregatorTool

TOOL_REGISTRY = {}

def register_tool(name: str, tool):
    TOOL_REGISTRY[name] = tool


# Register real tools
register_tool("rag_tool", rag_tool)
register_tool("summarizer_tool", SummarizerTool())
register_tool("web_search_tool", web_search_tool)
register_tool("real_llm", RealLLMTool())
register_tool("aggregator_tool", AggregatorTool())
