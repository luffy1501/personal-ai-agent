from app.tools.interface import BaseTool
from app.models.mcp import MCPToolCall
from app.memory.cache_store import get_context
from app.memory.thread_store import get_thread

class SummarizerTool(BaseTool):
    name = "summarizer_tool"

    async def run(self, call: MCPToolCall):
        """
        Summarizes the research so far using:
        - Context Cache (retrieved knowledge)
        - Thread Memory (conversation flow)
        """

        if not call.session_id:
            return {
                "error": "session_id is required for summarization"
            }

        context = get_context(call.session_id)
        thread = get_thread(call.session_id)

        if not context and not thread:
            return {
                "summary": "No research data available yet."
            }

        # Build summarization prompt
        prompt = "Summarize the research so far.\n\n"

        if context:
            prompt += "Retrieved Knowledge:\n"
            for chunk in context:
                prompt += f"- {chunk.text}\n"

        if thread:
            prompt += "\nDiscussion Flow:\n"
            for msg in thread:
                if msg.role == "user":
                    prompt += f"User asked: {msg.content}\n"
                else:
                    prompt += f"Assistant replied: {msg.content}\n"

        prompt += "\nProvide a concise, structured summary."

        # IMPORTANT:
        # We do NOT call the LLM directly here.
        # The dispatcher / final LLM call handles generation.

        return {
            "summary_prompt": prompt
        }
