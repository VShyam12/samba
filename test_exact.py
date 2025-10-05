#!/usr/bin/env python3

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

# Set up logging
import logging
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

API_KEY = os.getenv("SAMBANOVA_API_KEY")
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
api_url = "https://api.sambanova.ai/v1/chat/completions"
model = "Meta-Llama-3.1-8B-Instruct"
messages = [
    {"role": "system", "content": "You are a professional translator. Translate the text exactly as provided, maintaining the original meaning and style. Only return the translated text, with no explanations or additional text."},
    {"role": "user", "content": f"Translate this text from English to Spanish: \"Hello\""}
]

print(f"Testing exact service configuration:")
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
    else:
        print(f"FAILED: {response.text}")
        
except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()