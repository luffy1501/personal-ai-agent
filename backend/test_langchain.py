from langchain_google_genai import ChatGoogleGenerativeAI
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("API Key not found")
    exit(1)

print("Initializing ChatGoogleGenerativeAI...")
llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash",
    google_api_key=api_key
)

print("Invoking...")
try:
    response = llm.invoke("Hello from langchain test")
    print(f"Response: {response.content}")
except Exception as e:
    print(f"Error: {e}")
