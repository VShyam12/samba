#!/usr/bin/env python3
import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables from the parent directory's .env file
load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / '.env')

print("Environment variables loaded:")
print(f"SAMBANOVA_API_KEY: {os.getenv('SAMBANOVA_API_KEY', 'NOT SET')}")
print(f"SAMBANOVA_API_URL: {os.getenv('SAMBANOVA_API_URL', 'NOT SET')}")
print(f"SAMBANOVA_AUDIO_API_URL: {os.getenv('SAMBANOVA_AUDIO_API_URL', 'NOT SET')}")
print(f"SAMBANOVA_BASE_URL: {os.getenv('SAMBANOVA_BASE_URL', 'NOT SET')}")
print(f"SAMBANOVA_CHAT_ENDPOINT: {os.getenv('SAMBANOVA_CHAT_ENDPOINT', 'NOT SET')}")