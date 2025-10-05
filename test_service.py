#!/usr/bin/env python3

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

# Set up logging
import logging
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')

# Import the actual service
from api.sambanova_service import translate_text

# Test the function directly
try:
    result = translate_text("Hello", "es", "en")
    print(f"FINAL RESULT: {result}")
except Exception as e:
    print(f"FINAL ERROR: {e}")
    import traceback
    traceback.print_exc()