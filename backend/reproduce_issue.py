import requests
import json
import time

# Wait for server to start
# Server is already running
# time.sleep(5)

url = "http://localhost:8001/query/"
payload = {
    "user_id": "test_user",
    "session_id": "test_session",
    "notebook_id": "",
    "query": "Hello, how are you?"
}

try:
    print("Sending request...")
    response = requests.post(url, json=payload)
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Result Keys: {data.get('result', {}).keys() if isinstance(data.get('result'), dict) else 'Not a dict'}")
    if isinstance(data.get('result'), dict) and 'answer' in data['result']:
        print("✅ Structure is correct: result.answer exists")
    else:
        print("❌ Structure is INCORRECT")
    print(f"Response: {response.text[:200]}...")
except Exception as e:
    print(f"Error: {e}")
