#!/usr/bin/env python3
"""Test the translate_text function directly"""

import sys
import os
sys.path.append('backend')

# Set environment variables first
os.environ['SAMBANOVA_API_KEY'] = '9394e7e4-9ae0-4f98-934e-b92c4f22b9c4'
os.environ['SAMBANOVA_API_URL'] = 'https://api.sambanova.ai/v1/chat/completions'
os.environ['SAMBANOVA_AUDIO_API_URL'] = 'https://api.sambanova.ai/v1/audio/transcriptions'

from api.sambanova_service import translate_text

print("Testing translate_text function directly...")
try:
    result = translate_text('Hello', 'es', 'en')
    print(f"Result: {result}")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()