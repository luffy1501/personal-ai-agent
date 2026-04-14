import sys
import os

print(f"Python Executable: {sys.executable}")
print(f"Python Version: {sys.version}")

try:
    import duckduckgo_search
    print(f"duckduckgo_search version: {duckduckgo_search.__version__}")
except ImportError:
    print("duckduckgo_search not installed")

try:
    from ddgs import DDGS
    print("Successfully imported DDGS from ddgs")
except ImportError as e:
    print(f"Failed to import DDGS from ddgs: {e}")

try:
    import redis
    print(f"redis version: {redis.__version__}")
except ImportError:
    print("redis not installed")
