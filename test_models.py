#!/usr/bin/env python3

import requests
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

API_KEY = os.getenv("SAMBANOVA_API_KEY")
print(f"API Key: {API_KEY[:10]}..." if API_KEY else "No API key found")

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

url = "https://api.sambanova.ai/v1/chat/completions"

# Test each model individually
models_to_test = [
    "Meta-Llama-3.1-8B-Instruct",
    "Meta-Llama-3.2-3B-Instruct", 
    "deepseek-v3-0324",
    "sambanova/opt-6.7b"
]

for model in models_to_test:
    data = {
        "model": model,
        "messages": [
            {"role": "system", "content": "You are a helpful assistant that translates text."},
            {"role": "user", "content": "Translate 'Hello' to Spanish"}
        ],
        "temperature": 0.3,
        "max_tokens": 100
    }

    print(f"\n=== Testing model: {model} ===")
    try:
        response = requests.post(url, headers=headers, json=data)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"SUCCESS: {result['choices'][0]['message']['content']}")
        else:
            print(f"FAILED: {response.text}")
            
    except Exception as e:
        print(f"ERROR: {e}")