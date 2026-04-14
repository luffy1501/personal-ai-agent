
from app.memory.redis_manager import get_redis_client
import time

print("Starting test...")
start = time.time()
client = get_redis_client()
duration = time.time() - start
print(f"Client type: {type(client)}")
print(f"Duration: {duration:.2f}s")
print("Test complete.")
