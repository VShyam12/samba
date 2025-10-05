#!/usr/bin/env python3

import os
from dotenv import load_dotenv

# Load environment variables from .env file
print("Current working directory:", os.getcwd())
print(".env file exists:", os.path.exists('.env'))

load_dotenv(override=True)

print("After loading .env:")
print("SAMBANOVA_API_KEY:", os.getenv('SAMBANOVA_API_KEY', 'NOT FOUND'))
print("All environment variables:")
for key, value in os.environ.items():
    if 'SAMBANOVA' in key:
        print(f"{key}: {value}")