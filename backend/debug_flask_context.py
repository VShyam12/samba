import os
import sys
import logging

# Set up logging like the Flask app does
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('logs/backend.log')
    ]
)

logger = logging.getLogger(__name__)

# Import the exact same modules as the Flask app
from dotenv import load_dotenv
load_dotenv(override=True)

# Import the exact same service functions
from api.sambanova_service import (
    translate_text, get_supported_languages, check_translation_service,
    validate_api_key, transcribe_speech
)

print("=== Testing in Flask-like context ===")
print(f"SAMBANOVA_API_KEY exists: {'SAMBANOVA_API_KEY' in os.environ}")
print(f"SAMBANOVA_API_URL: {os.environ.get('SAMBANOVA_API_URL', 'NOT SET')}")

# Test the translation service check
print(f"Translation service check: {check_translation_service()}")

# Test the exact same call that the Flask app makes
try:
    print("Calling translate_text('Hello', 'en', 'es')...")
    result = translate_text('Hello', 'en', 'es')
    print(f"Result: {result}")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()

# Test the exact same call that /test-translate makes
try:
    print("\nCalling translate_text('Hello', 'es', 'en')...")
    result = translate_text('Hello', 'es', 'en')
    print(f"Result: {result}")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()