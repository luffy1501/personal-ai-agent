from duckduckgo_search import DDGS
import json

print("Testing DDGS direct...")
results = DDGS().text("latest python version", max_results=3)
print(json.dumps(results, indent=2))
