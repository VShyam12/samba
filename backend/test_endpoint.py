import requests
import json

# Test the /test-translate endpoint (GET method)
url = "http://localhost:5000/test-translate"

try:
    response = requests.get(url)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Error: {e}")

# Test the /translate endpoint (POST method)
url2 = "http://localhost:5000/translate"
payload = {
    "text": "Hello",
    "source_lang": "en",
    "target_lang": "es"
}

headers = {
    "Content-Type": "application/json"
}

try:
    response2 = requests.post(url2, json=payload, headers=headers)
    print(f"\n--- /translate endpoint ---")
    print(f"Status Code: {response2.status_code}")
    print(f"Response: {response2.text}")
except Exception as e:
    print(f"Error: {e}")