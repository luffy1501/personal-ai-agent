# backend/app/services/prompt_builder.py
from typing import List, Optional
from app.models.memory_models import ContextChunk


from app.models.memory_models import ResearchState

def build_prompt(
    user_query: str, 
    context: List[ContextChunk], 
    research_state: Optional[ResearchState] = None
) -> str:
    """
    Builds a prompt based on grounding status.
    - Context exists -> Strict NotebookLM-style grounding.
    - No context -> General knowledge fallback.
    """
    prompt_header = "You are a research assistant."
    
    if research_state:
        prompt_header += "\n\n--- CURRENT RESEARCH STATUS ---\n"
        if research_state.open_questions:
            prompt_header += f"Open Questions: {', '.join(research_state.open_questions)}\n"
        if research_state.next_steps:
            prompt_header += f"Suggested Next Steps: {', '.join(research_state.next_steps)}\n"
        prompt_header += "-------------------------------\n"

    if context:
        #  STRICT GROUNDING MODE
        prompt = (
            f"{prompt_header}\n"
            "You are a strict research assistant. Use ONLY the provided context to answer the question.\n"
            "Do not use outside knowledge. If the answer is not in the context, say you don't know.\n\n"
            "--- CONTEXT ---\n"
        )
        for chunk in context:
            source_info = f"[Source: {chunk.source}, Page: {chunk.page}]"
            prompt += f"{chunk.text}\n{source_info}\n\n"
        
        prompt += "--- END CONTEXT ---\n\n"
        prompt += f"Question: {user_query}\n"
        prompt += "Answer (cite sources if possible):"
        
    else:
        #  FALLBACK MODE (General Knowledge or Research State)
        
        if research_state:
            # Case 2A: No RAG chunks, but we have Research State (Progress)
            prompt = (
                f"{prompt_header}\n"
                "The user asked a question. No specific document chunks were found, "
                "but you have the CURRENT RESEARCH STATUS above.\n"
                "Answer using the Research Status (facts, next steps, open questions) if relevant.\n"
                "If the question is unrelated to the status, use general knowledge but mention you checked the research state.\n\n"
                f"Question: {user_query}\n"
                "Answer:"
            )
        else:
            # Case 2B: No Context AND No Research State (Total Cold Start)
            prompt = (
                "You are a helpful AI research assistant.\n"
                "The user asked a question, but no relevant documents resulted from the search.\n"
                "Answer the question using your general knowledge, but explicitly mention that "
                "you couldn't find this information in their uploaded documents.\n\n"
                f"Question: {user_query}\n"
                "Answer:"
            )

    return prompt
