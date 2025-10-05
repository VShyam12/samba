#!/usr/bin/env python3

import requests
import json

# Test the Flask app endpoints
BASE_URL = "http://localhost:5000"

print("=== Testing Flask app debug endpoint ===")
try:
    response = requests.get(f"{BASE_URL}/test-translate")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Success: {data.get('success')}")
        print(f"Translation: {data.get('translation')}")
except Exception as e:
    print(f"Error: {e}")

print("\n=== Testing /translate endpoint ===")
try:
    data = {
        "text": "Hello, how are you?",
        "source_lang": "en",
        "target_lang": "es"
    }
    response = requests.post(f"{BASE_URL}/translate", json=data)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"Translation: {result.get('translation')}")
except Exception as e:
    print(f"Error: {e}")

print("\n=== Testing /health endpoint ===")
try:
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Service: {data.get('service')}")
        print(f"Status: {data.get('status')}")
        print(f"Translation Service: {data.get('translation_service')}")
except Exception as e:
    print(f"Error: {e}")