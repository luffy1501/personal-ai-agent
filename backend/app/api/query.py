# # # backend/app/api/query.py
# # from fastapi import APIRouter
# # from pydantic import BaseModel
# # from app.services.tool_dispatcher import dispatch_tool
# # from app.models.mcp import MCPToolCall
# # import uuid

# # router = APIRouter()

# # class QueryRequest(BaseModel):
# #     user_id: str
# #     session_id: str
# #     query: str

# # @router.post("/")
# # async def handle_query(payload: QueryRequest):
# #     """
# #     Entry point for user queries.
# #     For now, we directly call mock LLM.
# #     Later -> Planner Agent will orchestrate tools here.
# #     """
# #     call = MCPToolCall(
# #         call_id=str(uuid.uuid4()),
# #         tool_name="mock_llm",
# #         user_id=payload.user_id,
# #         session_id=payload.session_id,
# #         query=payload.query,
# #     )

# #     response = await dispatch_tool(call)
# #     return response

# # Update: 2
# # # backend/app/api/query.py
# # from fastapi import APIRouter
# # from pydantic import BaseModel
# # from app.services.tool_dispatcher import dispatch_tool
# # from app.models.mcp import MCPToolCall
# # from app.memory.thread_store import append_message
# # import uuid

# # router = APIRouter()

# # class QueryRequest(BaseModel):
# #     user_id: str
# #     session_id: str
# #     query: str

# # @router.post("/")
# # async def handle_query(payload: QueryRequest):
# #     """
# #     Entry point for user queries.
# #     """
# #     # 1 Store USER message in thread memory
# #     append_message(
# #         session_id=payload.session_id,
# #         role="user",
# #         content=payload.query
# #     )

# #     # 2 Create MCP call
# #     call = MCPToolCall(
# #         call_id=str(uuid.uuid4()),
# #         tool_name="mock_llm",
# #         user_id=payload.user_id,
# #         session_id=payload.session_id,
# #         query=payload.query,
# #     )

# #     # 3 Execute tool
# #     response = await dispatch_tool(call)

# #     # 4 Store ASSISTANT message in thread memory
# #     append_message(
# #         session_id=payload.session_id,
# #         role="assistant",
# #         content=str(response.result)
# #     )

# #     return response


# # # Update 3
# # # backend/app/api/query.py
# # from fastapi import APIRouter
# # from pydantic import BaseModel
# # import uuid

# # from app.models.mcp import MCPToolCall
# # from app.services.tool_dispatcher import dispatch_tool
# # from app.memory.thread_store import append_message
# # from app.memory.cache_store import get_context
# # from app.services.prompt_builder import build_prompt

# # router = APIRouter()

# # class QueryRequest(BaseModel):
# #     user_id: str
# #     session_id: str
# #     query: str

# # @router.post("/")
# # async def handle_query(payload: QueryRequest):

# #     # 1 Store user message
# #     append_message(payload.session_id, "user", payload.query)

# #     # 2 Call RAG tool (simulating Planner decision)
# #     rag_call = MCPToolCall(
# #         call_id=str(uuid.uuid4()),
# #         tool_name="mock_rag",
# #         user_id=payload.user_id,
# #         session_id=payload.session_id,
# #         query=payload.query,
# #     )
# #     await dispatch_tool(rag_call)

# #     # 3 Fetch context populated by RAG
# #     context = get_context(payload.session_id)

# #     # 4 Build grounded prompt
# #     prompt = build_prompt(payload.query, context)

# #     # 5 Call LLM tool
# #     llm_call = MCPToolCall(
# #         call_id=str(uuid.uuid4()),
# #         tool_name="mock_llm",
# #         user_id=payload.user_id,
# #         session_id=payload.session_id,
# #         query=prompt,
# #     )
# #     response = await dispatch_tool(llm_call)

# #     # 6 Store assistant message
# #     append_message(payload.session_id, "assistant", str(response.result))

# #     return response


# # Final Update
# # backend/app/api/query.py
# from fastapi import APIRouter
# from pydantic import BaseModel
# import uuid

# from app.models.mcp import MCPToolCall
# from app.services.tool_dispatcher import dispatch_tool
# from app.memory.thread_store import append_message
# from app.memory.cache_store import get_context
# from app.services.prompt_builder import build_prompt
# from app.services.planner import SimplePlanner

# router = APIRouter()
# planner = SimplePlanner()


# class QueryRequest(BaseModel):
#     user_id: str
#     session_id: str
#     query: str


# @router.post("/")
# async def handle_query(payload: QueryRequest):

#     # 1 Store user message
#     append_message(payload.session_id, "user", payload.query)

#     # 2 Fetch existing context
#     context = get_context(payload.session_id)

#     # 3 Planner decides next steps
#     decision = planner.decide(payload.query, context)
#     # print(f"[PLANNER] Tools selected: {decision.tools}")
#     print(
#         f"[PLANNER] Tools: {decision.tools} | "
#         f"Use context: {decision.use_context} | "
#         f"Reason: {decision.reason}"
#     )


#     # 4 Execute planner-selected tools
#     for tool_name in decision.tools:
#         call = MCPToolCall(
#             call_id=str(uuid.uuid4()),
#             tool_name=tool_name,
#             user_id=payload.user_id,
#             session_id=payload.session_id,
#             query=payload.query,
#         )
    
#     # RAG runs first, LLM runs after
#         response = await dispatch_tool(call)

#     # 5 Re-fetch context after RAG
#     context = get_context(payload.session_id)

#     # 6 Build grounded prompt
#     prompt = build_prompt(payload.query, context)

#     # 7 Final LLM call with grounded prompt
#     llm_call = MCPToolCall(
#         call_id=str(uuid.uuid4()),
#         tool_name="mock_llm",
#         user_id=payload.user_id,
#         session_id=payload.session_id,
#         query=prompt,
#     )

#     final_response = await dispatch_tool(llm_call)

#     # 8 Store assistant message
#     append_message(payload.session_id, "assistant", str(final_response.result))

#     return final_response

# backend/app/api/query.py

from fastapi import APIRouter
from pydantic import BaseModel
import uuid

from app.models.mcp import MCPToolCall
from app.services.tool_dispatcher import dispatch_tool
from app.memory.thread_store import append_message, get_thread_count, prune_thread
from app.memory.chat_store import get_chat_messages, store_summary, get_summary
from app.memory.cache_store import get_context
from app.services.prompt_builder import build_prompt
from app.services.planner import SimplePlanner
from app.memory.notebook_store import update_research_state, get_notebook
import json

router = APIRouter()
planner = SimplePlanner()

MAX_THREAD_LENGTH = 10

# -----------------------------
# Request schema
# -----------------------------
class QueryRequest(BaseModel):
    user_id: str
    session_id: str
    notebook_id: str
    query: str


# -----------------------------
# Main query endpoint
# -----------------------------
@router.post("/")
async def handle_query(payload: QueryRequest):

    # 0 Auto-Summarization & Pruning Check
    thread_len = get_thread_count(payload.session_id)
    if thread_len > MAX_THREAD_LENGTH:
        print(f"[AUTO-SUMMARIZER] Triggered (Length: {thread_len})")
        
        # 1. Get summary prompt from tool
        sum_call = MCPToolCall(
            call_id=str(uuid.uuid4()),
            tool_name="summarizer_tool",
            session_id=payload.session_id,
            query="auto-summarize"
        )
        sum_resp = await dispatch_tool(sum_call)
        
        if sum_resp.result and "summary_prompt" in sum_resp.result:
            # 2. Generate summary via LLM
            llm_sum_call = MCPToolCall(
                call_id=str(uuid.uuid4()),
                tool_name="real_llm",
                query=sum_resp.result["summary_prompt"]
            )
            llm_resp = await dispatch_tool(llm_sum_call)
            
            # 3. Store summary and prune
            if isinstance(llm_resp.result, dict) and "answer" in llm_resp.result:
                summary_text = llm_resp.result["answer"]
                store_summary(payload.session_id, summary_text)
                
                # 4.  EXTRACT & PROMOTE RESEARCH STATE
                # We ask LLM to extract structured insights
                extraction_prompt = (
                    "Analyze the following research summary and extract key stable updates.\n"
                    "Return strictly valid JSON with keys: facts, insights, open_questions, next_steps.\n\n"
                    f"Summary:\n{summary_text}\n\n"
                    "JSON:"
                )
                
                extract_call = MCPToolCall(
                    call_id=str(uuid.uuid4()),
                    tool_name="real_llm",
                    query=extraction_prompt
                )
                extract_resp = await dispatch_tool(extract_call)
                
                if isinstance(extract_resp.result, dict) and "answer" in extract_resp.result:
                    try:
                        # Attempt to parse JSON from LLM answer (simplified cleanup)
                        raw_json = extract_resp.result["answer"].replace("```json", "").replace("```", "").strip()
                        updates = json.loads(raw_json)
                        
                        # Promote to notebook memory
                        if payload.notebook_id:
                            update_research_state(payload.notebook_id, updates)
                            print(f"[RESEARCH_Promoter] Promoted insights to notebook {payload.notebook_id}")
                    except Exception as e:
                        print(f"[RESEARCH_Promoter] Failed to parse/promote insights: {e}")

                prune_thread(payload.session_id, keep_last_n=2)
                print(f"[AUTO-SUMMARIZER] Pruned thread. New Summary: {summary_text[:50]}...")

    # 1 Store user message in Thread Memory
    append_message(payload.session_id, "user", payload.query)

    # 2 Fetch Contexts
    chat_context = get_chat_messages(payload.session_id)
    
    # Fetch Research State early (for Planner)
    research_state = None
    if payload.notebook_id:
        nb = get_notebook(payload.notebook_id)
        if nb:
            research_state = nb.research_state

    # 3 Planner decides next steps
    # Now generic (accepts any kwargs)
    decision = planner.decide(
        query=payload.query, 
        context=chat_context, 
        research_state=research_state
    )
    
    print(
        f"[PLANNER] Tools: {decision.tools} | "
        f"Use context: {decision.use_context} | "
        f"Reason: {decision.reason}"
    )

    tool_response = None  # will hold last tool response (important)
    context = []           # safe default, overwritten below
    final_response = None  # safe default, overwritten below

    # 4 SWARM / AGGREGATOR FLOW
    if "aggregator_tool" in decision.tools:
        # A. Run RAG first if needed (to populate context)
        if "rag_tool" in decision.tools:
             rag_call = MCPToolCall(
                call_id=str(uuid.uuid4()),
                tool_name="rag_tool",
                user_id=payload.user_id,
                session_id=payload.session_id,
                query=payload.query,
                options={"notebook_id": payload.notebook_id}
             )
             await dispatch_tool(rag_call)
        
        # B. Fetch Context & Build Prompt
        context = get_context(payload.session_id)
        
        # Fetch research state
        research_state = None
        if payload.notebook_id:
            nb = get_notebook(payload.notebook_id)
            if nb: research_state = nb.research_state
            
        prompt = build_prompt(payload.query, context, research_state=research_state)

        # C. Run Aggregator with GROUNDED prompt
        print(f"[QUERY] Dispatching to Swarm Aggregator...")
        agg_call = MCPToolCall(
            call_id=str(uuid.uuid4()),
            tool_name="aggregator_tool",
            user_id=payload.user_id,
            session_id=payload.session_id,
            query=prompt, # Prompt contains the context!
            options={"notebook_id": payload.notebook_id}
        )
        final_response = await dispatch_tool(agg_call)
        
        # D. Normalize Output for Chat
        # Aggregator returns {"answer": ..., "sources": ...}
        # We ensure it looks like a standard LLM response for consistent handling
        

    else:
        # 5 STANDARD FLOW (No Swarm)
        # Execute other tools (like just RAG or Web Search)
        tool_response = None
        for tool_name in decision.tools:
            call = MCPToolCall(
                call_id=str(uuid.uuid4()),
                tool_name=tool_name,
                user_id=payload.user_id,
                session_id=payload.session_id,
                query=payload.query,
                options={"notebook_id": payload.notebook_id}
            )
            tool_response = await dispatch_tool(call)

        # Re-fetch context
        context = get_context(payload.session_id)
        
        research_state = None
        if payload.notebook_id:
            nb = get_notebook(payload.notebook_id)
            if nb: research_state = nb.research_state

        # Build prompt
        if "summarizer_tool" in decision.tools:
            if not tool_response or not tool_response.result:
                raise RuntimeError("Summarizer tool did not return a prompt")
            prompt = tool_response.result.get("summary_prompt")
        else:
            prompt = build_prompt(payload.query, context, research_state=research_state)

        # Final LLM call
        llm_call = MCPToolCall(
            call_id=str(uuid.uuid4()),
            tool_name="real_llm",
            user_id=payload.user_id,
            session_id=payload.session_id,
            query=prompt,
        )
        final_response = await dispatch_tool(llm_call)

    # ---------------------------------------------------------
    # 6 Common Finalization (Metadata & Storage)
    # ---------------------------------------------------------
    
    # NotebookLM-style Grounding Metadata
    is_grounded = (len(context) > 0) or (research_state is not None)
    source_types = list(set(c.source for c in context if c.source))
    if research_state and not source_types:
        source_types = ["Internal Research State"]
    
    final_response.metadata.update({
        "grounded": is_grounded,
        "source_count": len(context),
        "source_types": source_types
    })

    # Store assistant message in Thread Memory
    # Handle dict result safely
    response_content = str(final_response.result)
    if isinstance(final_response.result, dict):
        response_content = json.dumps(final_response.result) # Better for JSON parsing in frontend

    append_message(
        payload.session_id,
        "assistant",
        response_content
    )

    return final_response

