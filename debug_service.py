#!/usr/bin/env python3

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

# Set up logging to capture everything
import logging
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')

# Import the service modules
import api.sambanova_service as service

# Test the API key validation first
print("=== Testing API Key Validation ===")
try:
    service.validate_api_key()
    print("API Key validation: PASSED")
except Exception as e:
    print(f"API Key validation: FAILED - {e}")

# Test the exact API call
print("\n=== Testing Direct API Call ===")
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# Get the API key from the service
API_KEY = service.SAMBANOVA_API_KEY
print(f"API Key: {API_KEY[:10]}..." if API_KEY else "No API key found")

# Create session with retries (same as service)
session = requests.Session()
retries = Retry(
    total=3,
    backoff_factor=0.3,
    status_forcelist=[429, 500, 502, 503, 504]
)
session.mount('https://', HTTPAdapter(max_retries=retries))

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

# Test the exact same call as the service
api_url = service.SAMBANOVA_BASE_URL + service.SAMBANOVA_CHAT_ENDPOINT
model = "Meta-Llama-3.1-8B-Instruct"
messages = [
    {"role": "system", "content": "You are a professional translator. Translate the text exactly as provided, maintaining the original meaning and style. Only return the translated text, with no explanations or additional text."},
    {"role": "user", "content": f"Translate this text from English to Spanish: \"Hello\""}
]

print(f"URL: {api_url}")
print(f"Model: {model}")
print(f"Headers: {headers}")
print(f"Messages: {messages}")

try:
    response = session.post(
        api_url,
        headers=headers,
        json={
            "model": model,
            "messages": messages,
            "temperature": 0.3,
            "max_tokens": 1000
        },
        timeout=30
    )
    
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"SUCCESS: {result}")
        
        # Process the response like the service does
        if "choices" in result and len(result["choices"]) > 0:
            if "message" in result["choices"][0]:
                translation = result["choices"][0]["message"]["content"].strip()
            elif "text" in result["choices"][0]:
                translation = result["choices"][0]["text"].strip()
            else:
                translation = str(result["choices"][0]).strip()
            
            translation = translation.strip('"')  # Remove any surrounding quotes
            print(f"Extracted translation: {translation}")
        else:
            print("No choices found in response")
    else:
        print(f"FAILED: {response.text}")
        
except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()