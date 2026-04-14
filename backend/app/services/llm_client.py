from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq
from app.config import GEMINI_API_KEY, GROQ_API_KEY

class LLMWrapper:
    """Wrapper to make LLM callable with simple syntax."""
    
    def __init__(self, llm):
        self.llm = llm
    
    def __call__(self, prompt: str) -> str:
        """Allow calling llm(prompt) directly."""
        response = self.llm.invoke(prompt)
        return response.content
    
    def invoke(self, prompt: str) -> str:
        """Explicit invoke method."""
        response = self.llm.invoke(prompt)
        return response.content


def get_llm():
    """
    Initialize LLM using Groq (Llama 3) as default due to Gemini rate limits.
    """
    # Fallback to Groq if Gemini fails or as primary
    if GROQ_API_KEY:
        return get_groq_llm("llama-3.1-8b-instant")
    
    # Original Gemini fallback if Groq missing
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is not set in environment variables")
    
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash", 
        google_api_key=GEMINI_API_KEY,
        temperature=0.3,
        max_output_tokens=2048
    )
    
    return LLMWrapper(llm)


def get_groq_llm(model_name: str = "llama-3.1-8b-instant"):
    """
    Initialize Groq LLM (Llama 3, Mixtral, Gemma).
    """
    if not GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY is not set in environment variables")
    
    llm = ChatGroq(
        model_name=model_name,
        groq_api_key=GROQ_API_KEY,
        temperature=0.7,
        max_tokens=2048
    )
    
    return LLMWrapper(llm)