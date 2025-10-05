#!/usr/bin/env python3
"""Test script to verify environment variables are loaded correctly"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv(override=True)

print("Environment variables:")
print(f"SAMBANOVA_API_KEY: {os.getenv('SAMBANOVA_API_KEY', 'NOT SET')}")
print(f"SAMBANOVA_API_URL: {os.getenv('SAMBANOVA_API_URL', 'NOT SET')}")
print(f"SAMBANOVA_AUDIO_API_URL: {os.getenv('SAMBANOVA_AUDIO_API_URL', 'NOT SET')}")
print(f"LIBRE_TRANSLATE_URL: {os.getenv('LIBRE_TRANSLATE_URL', 'NOT SET')}")
print(f"SAMBANOVA_BASE_URL: {os.getenv('SAMBANOVA_BASE_URL', 'NOT SET')}")
print(f"SAMBANOVA_CHAT_ENDPOINT: {os.getenv('SAMBANOVA_CHAT_ENDPOINT', 'NOT SET')}")