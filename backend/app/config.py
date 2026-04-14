# # from pydantic_settings import BaseSettings


# # class Settings(BaseSettings):
# #     OPENAI_API_KEY: str | None = None
# #     GOOGLE_API_KEY: str | None = None

# #     model_config = {
# #         "env_file": ".env",
# #         "extra": "ignore"
# #     }


# # settings = Settings()

# import os
# from pathlib import Path
# from dotenv import load_dotenv

# # Get the backend directory (parent of app directory)
# backend_dir = Path(__file__).parent.parent
# env_path = backend_dir / ".env"

# # Load .env file with explicit path
# load_dotenv(dotenv_path=env_path)

# HUGGINGFACE_API_TOKEN = os.getenv("HUGGINGFACEHUB_API_TOKEN")

# if not HUGGINGFACE_API_TOKEN:
#     raise RuntimeError("HUGGINGFACEHUB_API_TOKEN not set")

# backend/app/config.py
import os
import secrets
from pathlib import Path
from dotenv import load_dotenv

# Get the backend directory (parent of app directory)
backend_dir = Path(__file__).parent.parent
env_path = backend_dir / ".env"

# Load .env file with explicit path
load_dotenv(dotenv_path=env_path)

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
REDIS_DB = int(os.getenv("REDIS_DB", "0"))

HUGGINGFACE_API_TOKEN = os.getenv("HUGGINGFACEHUB_API_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not HUGGINGFACE_API_TOKEN:
    raise RuntimeError("HUGGINGFACEHUB_API_TOKEN not set")

if not GROQ_API_KEY:
    raise RuntimeError("GROQ_API_KEY not set in .env file")

GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
GOOGLE_REDIRECT_URI = os.getenv("GOOGLE_REDIRECT_URI")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    print("Warning: GEMINI_API_KEY not set. LLM functionality may fail.")

# JWT secret for auth tokens.
# If not set in .env, a random one is auto-generated (tokens reset on server restart).
# For persistent tokens across restarts, add JWT_SECRET=<your-secret> to .env
JWT_SECRET = os.getenv("JWT_SECRET", secrets.token_hex(32))