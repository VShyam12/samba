#!/usr/bin/env python3
"""
Test script to debug SambaNova API issues
"""

import os
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get API configuration
SAMBANOVA_API_KEY = os.getenv("SAMBANOVA_API_KEY")
SAMBANOVA_API_URL = os.getenv("SAMBANOVA_API_URL", "https://api.sambanova.ai/v1/chat/completions")

print(f"API Key present: {bool(SAMBANOVA_API_KEY)}")
print(f"API Key length: {len(SAMBANOVA_API_KEY) if SAMBANOVA_API_KEY else 0}")
print(f"API URL: {SAMBANOVA_API_URL}")

if not SAMBANOVA_API_KEY:
    print("❌ ERROR: No API key found!")
    exit(1)

# Test different models
models_to_test = [
    "sambanova/opt-6.7b",
    "Meta-Llama-3.2-3B-Instruct", 
    "deepseek-v3-0324",
    "Llama-3.2-3B-Instruct",
    "Meta-Llama-3.1-8B-Instruct"
]

headers = {
    "Authorization": f"Bearer {SAMBANOVA_API_KEY}",
    "Content-Type": "application/json"
}

messages = [
    {
        "role": "system",
        "content": "You are a professional translator. Translate the text exactly as provided, maintaining the original meaning and style. Only return the translated text, with no explanations or additional text."
    },
    {
        "role": "user", 
        "content": "Translate this text from English to Spanish: \"Hello\""
    }
]

print("\n" + "="*50)
print("TESTING SAMBANOVA API MODELS")
print("="*50)

for model in models_to_test:
    print(f"\n🔄 Testing model: {model}")
    try:
        response = requests.post(
            SAMBANOVA_API_URL,
            headers=headers,
            json={
                "model": model,
                "messages": messages,
                "temperature": 0.3,
                "max_tokens": 100
            },
            timeout=30
        )
        
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"   ✅ SUCCESS!")
            print(f"   Response: {result}")
            if "choices" in result and len(result["choices"]) > 0:
                translation = result["choices"][0]["message"]["content"].strip()
                print(f"   Translation: {translation}")
                break
        else:
            print(f"   ❌ FAILED: {response.text}")
            
    except Exception as e:
        print(f"   ❌ ERROR: {str(e)}")

print("\n" + "="*50)
print("TESTING ALTERNATIVE ENDPOINT")
print("="*50)

# Test alternative endpoint
alternative_url = "https://api.sambanova.ai/v1/completions"
print(f"\n🔄 Testing alternative endpoint: {alternative_url}")

try:
    response = requests.post(
        alternative_url,
        headers=headers,
        json={
            "model": "sambanova/opt-6.7b",
            "prompt": "Translate this text from English to Spanish: \"Hello\"",
            "temperature": 0.3,
            "max_tokens": 100
        },
        timeout=30
    )
    
    print(f"   Status Code: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"   ✅ SUCCESS!")
        print(f"   Response: {result}")
    else:
        print(f"   ❌ FAILED: {response.text}")
        
except Exception as e:
    print(f"   ❌ ERROR: {str(e)}")

print("\n" + "="*50)
print("API TEST COMPLETE")
print("="*50)