import sys
import os
sys.path.append(os.getcwd())

print("Importing app.memory.redis_manager...")
try:
    import app.memory.redis_manager
    print("OK")
except Exception as e:
    print(f"Failed: {e}")

print("Importing app.models.memory_models...")
try:
    import app.models.memory_models
    print("OK")
except Exception as e:
    print(f"Failed: {e}")

print("Importing app.memory.thread_store...")
try:
    import app.memory.thread_store
    print("OK")
except Exception as e:
    print(f"Failed: {e}")

print("Importing app.memory.chat_store...")
try:
    import app.memory.chat_store
    print("OK")
except Exception as e:
    print(f"Failed: {e}")

print("Importing app.memory.cache_store...")
try:
    import app.memory.cache_store
    print("OK")
except Exception as e:
    print(f"Failed: {e}")

print("Importing app.memory.notebook_store...")
try:
    import app.memory.notebook_store
    print("OK")
except Exception as e:
    print(f"Failed: {e}")

print("Importing app.api.memory...")
try:
    import app.api.memory
    print("OK")
except Exception as e:
    print(f"Failed: {e}")

print("Importing app.api.query...")
try:
    import app.api.query
    print("OK")
except Exception as e:
    print(f"Failed: {e}")
