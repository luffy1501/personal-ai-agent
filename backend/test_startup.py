"""
Test that all app modules import cleanly - same as server startup.
Run from the backend directory.
"""
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, os.getcwd())

print("Testing startup imports...")

steps = [
    ("dotenv", "from dotenv import load_dotenv; load_dotenv()"),
    ("app.config", "import app.config"),
    ("app.memory.redis_manager", "from app.memory.redis_manager import get_redis_client"),
    ("app.memory.chunk_store", "from app.memory.chunk_store import store_chunks, get_chunks"),
    ("app.memory.cache_store", "from app.memory.cache_store import store_context, get_context"),
    ("agent.ingestion.embedder", "from agent.ingestion.embedder import get_embeddings"),
    ("agent.retrieval.retriever", "from agent.retrieval.retriever import retrieve_context"),
    ("agent.retrieval.rag_tool", "from agent.retrieval.rag_tool import rag_tool"),
    ("app.tools.registry", "from app.tools.registry import TOOL_REGISTRY"),
    ("app.services.ingest_service", "from app.services.ingest_service import process_and_index_document"),
    ("app.api.ingest", "from app.api.ingest import router"),
    ("app.api.memory", "from app.api.memory import router"),
    ("app.api.query", "from app.api.query import router"),
    ("app.main", "import app.main"),
]

failed = []
for name, stmt in steps:
    try:
        exec(stmt)
        print(f"  OK  {name}")
    except Exception as e:
        print(f"  FAIL {name}: {type(e).__name__}: {e}")
        failed.append(name)

print()
if failed:
    print(f"FAILED: {failed}")
    sys.exit(1)
else:
    print("ALL IMPORTS OK - server should start cleanly!")
