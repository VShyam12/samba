import requests
import json
import os

# First, let's check what environment variables are available in the Flask context
print("=== Testing Flask app debug endpoint ===")

# Test the /test-translate endpoint
url = "http://localhost:5000/test-translate"
response = requests.get(url)
print(f"Status Code: {response.status_code}")
print(f"Response: {response.text}")

# Let's also test the /translate endpoint with the exact same parameters
# that worked in our direct tests
url2 = "http://localhost:5000/translate"
payload = {
    "text": "Hello",
    "source_lang": "en", 
    "target_lang": "es"
}

headers = {
    "Content-Type": "application/json"
}

print("\n=== Testing /translate endpoint ===")
response2 = requests.post(url2, json=payload, headers=headers)
print(f"Status Code: {response2.status_code}")
print(f"Response: {response2.text}")

# Let's also check the health endpoint
print("\n=== Testing /health endpoint ===")
health_url = "http://localhost:5000/health"
health_response = requests.get(health_url)
print(f"Status Code: {health_response.status_code}")
print(f"Response: {health_response.text}")