# # # backend/app/services/tool_dispatcher.py
# # from app.tools.registry import TOOL_REGISTRY
# # from app.models.mcp import MCPToolCall, MCPToolResponse, MCPStatus
# # from datetime import datetime

# # async def dispatch_tool(call: MCPToolCall) -> MCPToolResponse:
# #     tool = TOOL_REGISTRY.get(call.tool_name)

# #     if not tool:
# #         raise KeyError(f"Tool {call.tool_name} not registered")

# #     try:
# #         result = await tool.run(call)
# #         return MCPToolResponse(
# #             call_id=call.call_id,
# #             tool_name=call.tool_name,
# #             status=MCPStatus.OK,
# #             result=result,
# #             created_at=datetime.utcnow(),
# #         )
# #     except Exception as e:
# #         return MCPToolResponse(
# #             call_id=call.call_id,
# #             tool_name=call.tool_name,
# #             status=MCPStatus.ERROR,
# #             error=str(e),
# #             created_at=datetime.utcnow(),
# #         )

# # backend/app/services/tool_dispatcher.py
# from datetime import datetime
# from app.tools.registry import TOOL_REGISTRY
# from app.models.mcp import MCPToolCall, MCPToolResponse, MCPStatus
# from app.memory.cache_store import store_context
# from app.models.memory_models import ContextChunk


# async def dispatch_tool(call: MCPToolCall) -> MCPToolResponse:
#     tool = TOOL_REGISTRY.get(call.tool_name)

#     if not tool:
#         raise KeyError(f"Tool {call.tool_name} not registered")

#     try:
#         print(f"[DISPATCHER] Executing tool: {call.tool_name}")
        
#         # * Handle both function-based and class-based tools
#         if callable(tool) and not hasattr(tool, 'run'):
#             # Plain async function (like rag_tool)
#             print(f"[DISPATCHER] Tool is a plain function")
#             tool_response = await tool(call)
#         elif hasattr(tool, 'run'):
#             # Class-based tool with .run() method (like RealLLMTool)
#             print(f"[DISPATCHER] Tool is a class with .run() method")
#             tool_response = await tool.run(call)
#         else:
#             raise TypeError(f"Tool {call.tool_name} is neither a callable function nor has a .run() method")

#         # If MCPToolResponse, extract result
#         if hasattr(tool_response, "result"):
#             result = tool_response.result
#         else:
#             result = tool_response


#         # * DEBUG: Check what we got from the tool
#         print(f"[DISPATCHER] Tool name: {call.tool_name}")
#         print(f"[DISPATCHER] Session ID: {call.session_id}")
#         print(f"[DISPATCHER] Result type: {type(result)}")
#         print(f"[DISPATCHER] Result is list: {isinstance(result, list)}")
#         print(f"[DISPATCHER] Result content: {result}")
        
#         # * Store context ONLY if session_id exists AND it's the rag_tool
#         if call.tool_name == "rag_tool" and call.session_id and isinstance(result, list) and result:
#             print(f"[DISPATCHER] OK Condition passed - Attempting to store context for session: {call.session_id}")
#             print(f"[DISPATCHER] Result type: {type(result)}, Length: {len(result)}")
#             print(f"[DISPATCHER] First item sample: {result[0] if result else 'empty'}")
            
#             context_chunks = []

#             for idx, item in enumerate(result):
#                 if isinstance(item, dict) and "text" in item:
#                     metadata = item.get("metadata", {})

#                     context_chunks.append(
#                         ContextChunk(
#                             chunk_id=f"{call.call_id}_{idx}",
#                             text=item["text"],
#                             source=metadata.get("source_name"),
#                             page=metadata.get("page"),
#                             score=None
#                         )
#                     )

#             print(f"[DISPATCHER] Created {len(context_chunks)} context chunks")
            
#             if context_chunks:
#                 print(f"[DISPATCHER] Storing {len(context_chunks)} chunks to Redis for session {call.session_id}")
#                 store_context(call.session_id, context_chunks)
#                 print(f"[DISPATCHER] OK Context stored successfully")
#             else:
#                 print(f"[DISPATCHER] ! No context chunks created - check result format")
#         else:
#             print(f"[DISPATCHER] ! Context storage condition FAILED")
#             print(f"  - Tool is rag_tool: {call.tool_name == 'rag_tool'}")
#             print(f"  - Has session_id: {bool(call.session_id)}")
#             print(f"  - Result is list: {isinstance(result, list)}")
#             print(f"  - Result not empty: {bool(result) if isinstance(result, list) else 'N/A'}")



#         return MCPToolResponse(
#             call_id=call.call_id,
#             tool_name=call.tool_name,
#             status=MCPStatus.OK,
#             result=result,
#             created_at=datetime.utcnow(),
#         )


#     except Exception as e:
#         return MCPToolResponse(
#             call_id=call.call_id,
#             tool_name=call.tool_name,
#             status=MCPStatus.ERROR,
#             error=str(e),
#             created_at=datetime.utcnow(),
#         )

from datetime import datetime
from typing import Any

from app.tools.registry import TOOL_REGISTRY
from app.models.mcp import MCPToolCall, MCPToolResponse, MCPStatus
from app.memory.cache_store import store_context
from app.memory.chat_store import append_message
from app.models.memory_models import ContextChunk


async def dispatch_tool(call: MCPToolCall) -> MCPToolResponse:
    """
    Central MCP dispatcher.
    - Executes tools
    - Stores RAG context
    - Stores chat memory AFTER LLM response
    - Wraps results into MCPToolResponse
    """

    tool = TOOL_REGISTRY.get(call.tool_name)

    if not tool:
        raise KeyError(f"Tool {call.tool_name} not registered")

    print(f"[DISPATCHER] Executing tool: {call.tool_name}")

    try:
        # --------------------------------------------------
        # 1 Execute tool
        # --------------------------------------------------
        if callable(tool) and not hasattr(tool, "run"):
            result: Any = await tool(call)
        else:
            result: Any = await tool.run(call)

        print(f"[DISPATCHER] Result type: {type(result)}")

        # --------------------------------------------------
        # 2 Store RAG context (retrieval memory)
        # --------------------------------------------------
        if (
            call.tool_name == "rag_tool"
            and call.session_id
            and isinstance(result, list)
            and len(result) > 0
        ):
            context_chunks = []

            for idx, item in enumerate(result):
                if not isinstance(item, dict) or "text" not in item:
                    continue

                metadata = item.get("metadata", {})

                context_chunks.append(
                    ContextChunk(
                        chunk_id=f"{call.call_id}_{idx}",
                        text=item["text"],
                        source=metadata.get("source"),
                        page=metadata.get("page"),
                        score=None,
                    )
                )

            if context_chunks:
                store_context(call.session_id, context_chunks)
                print(
                    f"[DISPATCHER] OK Stored {len(context_chunks)} RAG chunks "
                    f"for session {call.session_id}"
                )

        # --------------------------------------------------
        # 3 Store CHAT memory ( missing step  FIXED)
        # --------------------------------------------------
        if call.tool_name == "real_llm" and call.session_id:
            # User message
            append_message(
                session_id=call.session_id,
                role="user",
                content=call.query
            )

            # Assistant message
            if isinstance(result, dict) and "response" in result:
                append_message(
                    session_id=call.session_id,
                    role="assistant",
                    content=result["response"]
                )

        # --------------------------------------------------
        # 4 Wrap MCP response
        # --------------------------------------------------
        return MCPToolResponse(
            call_id=call.call_id,
            tool_name=call.tool_name,
            status=MCPStatus.OK,
            result=result,
            created_at=datetime.utcnow(),
        )

    except Exception as e:
        print(f"[DISPATCHER] X Tool execution failed: {e}")

        return MCPToolResponse(
            call_id=call.call_id,
            tool_name=call.tool_name,
            status=MCPStatus.ERROR,
            error=str(e),
            created_at=datetime.utcnow(),
        )
