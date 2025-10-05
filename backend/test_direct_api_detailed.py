#!/usr/bin/env python3
import os
import requests
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables from the parent directory's .env file
load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / '.env')

# Get environment variables
api_key = os.getenv('SAMBANOVA_API_KEY')
api_url = os.getenv('SAMBANOVA_API_URL')

print(f"API Key: {api_key[:10]}...")
print(f"API URL: {api_url}")

# Test the exact same API call that the service makes
headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

messages = [
    {
        "role": "system",
        "content": "You are a professional translator. Translate the text exactly as provided, maintaining the original meaning and style. Only return the translated text, with no explanations or additional text."
    },
    {
        "role": "user", 
        "content": f"Translate this text from English to Spanish: \"Hello\""
    }
]

payload = {
    "model": "Meta-Llama-3.1-8B-Instruct",
    "messages": messages,
    "temperature": 0.3,
    "max_tokens": 1000
}

print(f"Making request to: {api_url}")
print(f"Headers: {headers}")
print(f"Payload: {payload}")

try:
    response = requests.post(api_url, headers=headers, json=payload)
    print(f"Response status: {response.status_code}")
    print(f"Response headers: {response.headers}")
    print(f"Response text: {response.text}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"Response JSON: {result}")
        if 'choices' in result and len(result['choices']) > 0:
            translation = result['choices'][0]['message']['content'].strip()
            print(f"Translation: {translation}")
    else:
        print(f"Error: {response.status_code} - {response.text}")
        
except Exception as e:
    print(f"Exception: {e}")