from app.services.llm_client import get_groq_llm
from dotenv import load_dotenv
import os
import time

load_dotenv()

models = [
    "llama-3.1-8b-instant",
    "llama3-70b-8192",
    "mixtral-8x7b-32768",
    "gemma2-9b-it",
    "llama3-8b-8192" # Expected fail
]

print("Testing Groq models...")
for m in models:
    print(f"\n--- {m} ---")
    try:
        llm = get_groq_llm(m).llm
        response = llm.invoke("Hello")
        print(f"SUCCESS: {response.content}")
    except Exception as e:
        print(f"FAILED: {e}")
    time.sleep(1)
