# # backend/app/services/planner.py
# from typing import List
# from app.models.mcp import MCPToolCall
# from app.models.memory_models import ContextChunk


# class PlannerDecision:
#     """
#     Represents what the planner wants to do next.
#     """
#     def __init__(self, tools: List[str], use_context: bool = True):
#         self.tools = tools
#         self.use_context = use_context


# # class SimplePlanner:
# #     """
# #     V1 Planner (rule-based).
# #     Later replaced by LangChain / LangGraph planner.
# #     """

# #     def decide(self, query: str, context: List[ContextChunk]) -> PlannerDecision:
# #         """
# #         Decide which tools to call based on query and memory state.
# #         """

# #         # If no context exists, retrieve first
# #         if not context:
# #             # return PlannerDecision(tools=["mock_rag", "mock_llm"])
# #             return PlannerDecision(tools=["rag_tool"])

# #         # If context already exists, directly answer
# #         return PlannerDecision(tools=[])
# # backend/app/services/planner.py

# class SimplePlanner:
#     def decide(self, query: str, context):
#         # If no context exists, retrieve from vector store
#         if not context:
#             return PlannerDecision(tools=["rag_tool"])

#         # Otherwise answer directly
#         return PlannerDecision(tools=[])


# final update:
# backend/app/services/planner.py

from typing import List
from app.models.memory_models import ContextChunk


class PlannerDecision:
    """
    Represents what the planner wants to do next.
    """
    def __init__(
        self,
        tools: List[str],
        use_context: bool = True,
        reason: str = ""
    ):
        self.tools = tools
        self.use_context = use_context
        self.reason = reason


class SimplePlanner:
    """
    V2 Planner (memory-aware, intent-aware).
    Replaceable by LangGraph later.
    """

    SUMMARY_KEYWORDS = {
        "summarize",
        "summary",
        "summarise",
        "what have we covered",
        "so far",
        "recap"
    }
    WEB_SEARCH_KEYWORDS = {
        "search",
        "find",
        "latest",
        "recent",
        "on the web",
        "online",
        "news",
        "papers on",
    }
    DOC_KEYWORDS = {
        "document",
        "pdf",
        "file",
        "uploaded",
        "from my",
        "in the paper",
        "according to",
        "based on the",
        "from the report",
        "in the report",
        "from the document",
        "in the document",
        "research paper",
        "my notes",
        "drive file",
    }

    def decide(
        self,
        query: str,
        context: list,
        research_state=None
    ) -> PlannerDecision:

        q = query.lower().strip()
        
        # Detect state-based intent ("what next?", "status?")
        STATE_KEYWORDS = {"next step", "what next", "status", "progress", "open question"}
        if any(kw in q for kw in STATE_KEYWORDS) and research_state:
             return PlannerDecision(
                tools=[],  # Skip RAG, answer from state injection
                use_context=False,
                reason="Query can be answered from existing Research State"
            )

        # Detect web search intent
        if any(kw in q for kw in self.WEB_SEARCH_KEYWORDS):
            return PlannerDecision(
                tools=["web_search_tool"],
                use_context=False,
                reason="User requested external web search"
            )

        # Detect document / uploaded-file intent -> always go RAG first
        if any(kw in q for kw in self.DOC_KEYWORDS):
            return PlannerDecision(
                tools=["rag_tool", "aggregator_tool"],
                use_context=True,
                reason="Document-related query -> prioritise RAG chunk retrieval"
            )

        # 1 Detect summarization intent (DEPRECATED - Use Swarm)
        # if any(kw in q for kw in self.SUMMARY_KEYWORDS):
        #     return PlannerDecision(
        #         tools=["summarizer_tool"],
        #         use_context=True,
        #         reason="User requested summary of current research"
        #     )

        # 2 Default to Swarm Aggregator (User enforced)
        # Check standard RAG/Vector store AND External Swarm
        return PlannerDecision(
            tools=["rag_tool", "aggregator_tool"], 
            use_context=True,
            reason="Using RAG + Swarm Aggregation for comprehensive answer"
        )
