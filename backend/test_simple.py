#!/usr/bin/env python3
"""Simple test to check what's happening"""

import os
import sys
from pathlib import Path

# Add the backend directory to the Python path
sys.path.insert(0, str(Path(__file__).resolve().parent))

# Load environment variables the same way as start.py
from dotenv import load_dotenv
load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / '.env')

print("Environment variables:")
print(f"SAMBANOVA_API_KEY: {os.getenv('SAMBANOVA_API_KEY', 'NOT SET')[:10]}...")
print(f"SAMBANOVA_API_URL: {os.getenv('SAMBANOVA_API_URL', 'NOT SET')}")

# Import the service
from api.sambanova_service import translate_text, SAMBANOVA_API_KEY, SAMBANOVA_API_URL

print(f"\nService variables:")
print(f"SAMBANOVA_API_KEY: {SAMBANOVA_API_KEY[:10]}...")
print(f"SAMBANOVA_API_URL: {SAMBANOVA_API_URL}")

# Test the function
print(f"\nTesting translate_text...")
try:
    result = translate_text('Hello', 'es', 'en')
    print(f"Result: {result}")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()