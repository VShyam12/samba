import requests
import json
import os

# Test SambaNova API directly
api_key = "9394e7e4-9ae0-4f98-934e-b92c4f22b9c4"
url = "https://api.sambanova.ai/v1/chat/completions"

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

payload = {
    "model": "DeepSeek-V3-0324",
    "messages": [
        {
            "role": "user",
            "content": "Translate 'Hello world' to Spanish"
        }
    ],
    "max_tokens": 100,
    "temperature": 0.1
}

print("Testing SambaNova API...")
print(f"API Key: {api_key[:10]}...")
print(f"URL: {url}")

try:
    response = requests.post(url, headers=headers, json=payload, timeout=10)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
    
    if response.status_code == 200:
        data = response.json()
        print("✅ API Key is valid!")
        if "choices" in data:
            print(f"Translation: {data['choices'][0]['message']['content']}")
    else:
        print(f"❌ API Error: {response.status_code}")
        print(f"Error Message: {response.text}")
        
except Exception as e:
    print(f"❌ Connection Error: {str(e)}")
    print("This could be a network issue or invalid API key")