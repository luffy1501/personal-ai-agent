import asyncio
from typing import List, Dict, Any
from datetime import datetime
from app.models.mcp import MCPToolResponse, MCPStatus
from app.services.llm_client import get_llm, get_groq_llm
from agent.retrieval.web_search_tool import search_direct

class AggregatorTool:
    """
    Multi-LLM Swarm Aggregator.
    Queries multiple models + Web in parallel and synthesizes the best answer.
    """
    name = "aggregator_tool"
    description = "Queries multiple LLMs (Gemini, Llama3, Mixtral, Gemma) and Web, then aggregates results."

    async def run(self, call) -> MCPToolResponse:
        query = call.query
        if not query:
            return MCPToolResponse(
                call_id=call.call_id,
                tool_name=self.name,
                status=MCPStatus.ERROR,
                error="Query is required."
            )

        print(f"[AGGREGATOR] Starting Swarm for: {query}")

        # 1. Define the Swarm
        # Instantiate Gemini explicitly to ensure we try it (even if default is Groq)
        try:
             from langchain_google_genai import ChatGoogleGenerativeAI
             from app.config import GEMINI_API_KEY
             gemini_llm = ChatGoogleGenerativeAI(
                model="gemini-2.5-flash", 
                google_api_key=GEMINI_API_KEY,
                temperature=0.3
             )
             gemini_wrapper = type('Wrapper', (), {'invoke': lambda self, p: gemini_llm.invoke(p).content})()
        except Exception:
             gemini_wrapper = None

        tasks = [
            self._query_model("Llama 3.1", get_groq_llm("llama-3.1-8b-instant"), query),
            self._query_model("Mixtral 8x7b", get_groq_llm("mixtral-8x7b-32768"), query),
            self._query_model("Gemma 2 9b", get_groq_llm("gemma2-9b-it"), query),
            self._query_web(query)
        ]
        
        # Add Gemini only if initialized
        if gemini_wrapper:
             tasks.insert(0, self._query_model("Gemini 2.5", gemini_wrapper, query))

        # 2. Execute in Parallel
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # 3. Process Results
        responses = []
        for res in results:
            if isinstance(res, dict) and "error" not in res:
                responses.append(res)
            elif isinstance(res, dict) and "error" in res:
                 print(f"[AGGREGATOR] Model failed: {res['source']} - {res['error']}")
            elif isinstance(res, Exception):
                print(f"[AGGREGATOR] Task failed: {res}")

        # 4. Synthesize (The "Judge" - using Groq as it's reliable now)
        final_answer = await self._synthesize(query, responses)

        return {"answer": final_answer, "sources": responses}

    async def _query_model(self, name: str, llm, query: str) -> Dict[str, Any]:
        """Helper to query a single model safely."""
        try:
            if llm is None:
                 raise ValueError("Model client not initialized")
            
            # We use invoke() which is synchronous in our wrapper, 
            # so we run it in a thread to be async-friendly
            loop = asyncio.get_event_loop()
            # Handle both wrapper classes and raw LangChain objects if needed
            if hasattr(llm, 'invoke'):
                 if hasattr(llm, '__call__'): # Our wrapper
                      response = await loop.run_in_executor(None, llm.invoke, query)
                 else: # Raw LangChain
                      resp_obj = await loop.run_in_executor(None, llm.invoke, query)
                      response = resp_obj.content
            else:
                 response = str(llm)

            return {"source": name, "content": response}
        except Exception as e:
            return {"source": name, "error": str(e)}

    async def _query_web(self, query: str) -> Dict[str, Any]:
        """Helper to query web."""
        try:
            loop = asyncio.get_event_loop()
            # search_direct is synchronous
            results = await loop.run_in_executor(None, search_direct, query)
            return {"source": "Web Search (DuckDuckGo)", "content": results}
        except Exception as e:
            return {"source": "Web Search", "error": str(e)}

    async def _synthesize(self, query: str, responses: List[Dict[str, Any]]) -> str:
        """Synthesize responses using the Judge model (Gemini)."""
        
        candidates = ""
        for i, res in enumerate(responses):
            candidates += f"\n--- Source {i+1}: {res['source']} ---\n{res.get('content', 'No content')}\n"

        prompt = (
            f"You are the 'Judge' of an AI Swarm.\n"
            f"User Query: {query}\n\n"
            f"Below are responses from multiple AI models and web search:\n"
            f"{candidates}\n\n"
            f"Task: Synthesize a single, comprehensive, and accurate answer based on these inputs.\n"
            f"Resolve conflicts by favoring the most detailed and web-grounded information.\n"
            f"Do not mention 'Source 1' or 'Source 2' explicitly, just give the answer.\n"
            f"Final Answer:"
        )

        try:
            judge_llm = get_llm() # Use Default LLM (Groq) as Judge
            loop = asyncio.get_event_loop()
            
            # get_llm() returns a wrapper with .invoke that returns string
            final_response = await loop.run_in_executor(None, judge_llm.invoke, prompt)
            return final_response
        except Exception as e:
            return f"Synthesis failed: {e}. Returning raw Gemini response if available."
