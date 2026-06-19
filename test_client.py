import urllib.request
import json
import time

url = "http://127.0.0.1:8000/evaluate-code"
data = {
    "user_id": "usr_test123",
    "code": "def get_response(p):\n    return openai.ChatCompletion.create(model='gpt-4', messages=[{'role': 'user', 'content': p}])\n\ndef test_output():\n    assert get_response('ping') == 'pong'"
}

req = urllib.request.Request(
    url, 
    data=json.dumps(data).encode("utf-8"), 
    headers={"Content-Type": "application/json"},
    method="POST"
)

print("Waiting 2 seconds for server to initialize before making the request...")
time.sleep(2)

try:
    print(f"Sending POST request to {url}...")
    with urllib.request.urlopen(req) as response:
        res_data = response.read().decode("utf-8")
        print("\n[SUCCESS] Response received from FastAPI server:")
        print(json.dumps(json.loads(res_data), indent=2))
except Exception as e:
    print(f"\n[ERROR] Request failed: {e}")
