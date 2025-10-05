#!/usr/bin/env python3

import sys
import os

# Set the API key directly
os.environ["SAMBANOVA_API_KEY"] = "9394e7e4-9ae0-4f98-934e-b92c4f22b9c4"
os.environ["SAMBANOVA_API_URL"] = "https://api.sambanova.ai/v1/chat/completions"
os.environ["SAMBANOVA_AUDIO_API_URL"] = "https://api.sambanova.ai/v1/audio/transcriptions"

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

# Now test the actual service function
print("\n=== Testing Service Function ===")
try:
    result = service.translate_text("Hello", "es", "en")
    print(f"Service result: {result}")
except Exception as e:
    print(f"Service error: {e}")
    import traceback
    traceback.print_exc()