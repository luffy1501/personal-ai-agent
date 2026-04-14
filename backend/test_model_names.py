from langchain_google_genai import ChatGoogleGenerativeAI
import os
from dotenv import load_dotenv
import time

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

models_to_test = [
    "gemini-1.5-flash-001",
    "gemini-1.5-pro-latest",
    "gemini-pro",
    "gemini-1.0-pro"
]

print("Testing models...")
for model_name in models_to_test:
    print(f"\n--- Testing {model_name} ---")
    try:
        llm = ChatGoogleGenerativeAI(
            model=model_name,
            google_api_key=api_key
        )
        response = llm.invoke("Hello")
        print(f"SUCCESS: {response.content}")
        break  # distinct success, stop
    except Exception as e:
        print(f"FAILED: {e}")
        time.sleep(1) # avoid hitting rate limits too hard
