from app.services.llm_client import get_groq_llm
from dotenv import load_dotenv
import os

load_dotenv()

print("Testing Llama 3 on Groq...")
try:
    llm = get_groq_llm("llama3-8b-8192").llm
    response = llm.invoke("Hello from Groq test")
    print(f"SUCCESS: {response.content}")
except Exception as e:
    print(f"FAILED: {e}")
