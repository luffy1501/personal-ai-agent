from langchain_google_genai import ChatGoogleGenerativeAI
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

print("Testing gemini-pro...")
try:
    llm = ChatGoogleGenerativeAI(
        model="gemini-pro",
        google_api_key=api_key
    )
    response = llm.invoke("Hello")
    print(f"SUCCESS: {response.content}")
except Exception as e:
    print(f"FAILED: {e}")
