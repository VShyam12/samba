#!/usr/bin/env python3

import requests
import json

# Test the Flask app endpoints directly
BASE_URL = "http://localhost:5000"

print("=== Testing /test-translate endpoint ===")
try:
    response = requests.get(f"{BASE_URL}/test-translate", timeout=10)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Success: {data.get('success')}")
        print(f"Translation: {data.get('translation')}")
        print(f"Original: {data.get('original')}")
except Exception as e:
    print(f"Error: {e}")

print("\n=== Testing /health endpoint ===")
try:
    response = requests.get(f"{BASE_URL}/health", timeout=10)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Service: {data.get('service')}")
        print(f"Status: {data.get('status')}")
        print(f"Translation Service: {data.get('translation_service')}")
except Exception as e:
    print(f"Error: {e}")