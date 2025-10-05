import logging
import os
from typing import Dict, List, Optional
import requests
from datetime import datetime

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

LANGUAGE_NAMES = {
    'en': 'English',
    'es': 'Spanish', 
    'fr': 'French',
    'de': 'German',
    'it': 'Italian',
    'pt': 'Portuguese',
    'ru': 'Russian',
    'zh': 'Chinese',
    'ja': 'Japanese',
    'ar': 'Arabic',
    'hi': 'Hindi'
}

BASIC_TRANSLATIONS = {
    'en-es': {
        'hello': 'hola',
        'world': 'mundo',
        'thank you': 'gracias',
        'please': 'por favor',
        'goodbye': 'adiós',
    },
    'es-en': {
        'hola': 'hello',
        'mundo': 'world',
        'gracias': 'thank you',
        'por favor': 'please',
        'adiós': 'goodbye',
    }
}

def check_translation_service() -> bool:
    """Check if the translation service is responsive"""
    try:
        # Try to make a simple request to LibreTranslate
        response = requests.get('https://translate.argosopentech.com/languages')
        return response.status_code == 200
    except Exception as e:
        logger.error(f"Translation service check failed: {str(e)}")
        return False

def translate_text(text: str, target_lang: str, source_lang: str = 'auto') -> str:
    """Translate text using LibreTranslate API with local fallback"""
    try:
        # Try local translation first for basic phrases
        text_lower = text.lower().strip()
        lang_pair = f"{source_lang}-{target_lang}"
        if lang_pair in BASIC_TRANSLATIONS and text_lower in BASIC_TRANSLATIONS[lang_pair]:
            return BASIC_TRANSLATIONS[lang_pair][text_lower]
            
        # If not found locally, use LibreTranslate API
        url = "https://translate.argosopentech.com/translate"
        logger.info(f"Sending translation request: text='{text[:100]}...', source='{source_lang}', target='{target_lang}'")
        
        # Input validation
        if not text.strip():
            return "Error: Text to translate cannot be empty"
        
        if not target_lang.strip():
            return "Error: Target language is required"
            
        # Set up session with retries
        session = requests.Session()
        retries = requests.adapters.Retry(
            total=3,
            backoff_factor=0.3,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["POST"]
        )
        session.mount('https://', requests.adapters.HTTPAdapter(max_retries=retries, pool_connections=10, pool_maxsize=10))
        
        headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'User-Agent': 'LanguageTranslationApp/1.0'
        }
        
        response = session.post(
            url,
            json={
                "q": text.strip(),
                "source": "auto" if source_lang == "auto" else source_lang.strip(),
                "target": target_lang.strip(),
                "format": "text"
            },
            headers=headers,
            timeout=15
        )
        
        response.raise_for_status()  # Raise exception for non-200 status codes
        result = response.json()
        
        if 'translatedText' in result:
            return result['translatedText']
        else:
            logger.error(f"Unexpected response format: {result}")
            return result  # Return full response for debugging
        logger.debug(f"Translation API response: {result}")  # Log the full response for debugging
        
        # Check for both possible response formats
        if 'translatedText' in result:
            translated_text = result['translatedText']
            logger.info(f"Translation successful: '{text}' -> '{translated_text}'")
            return translated_text
        else:
            logger.error(f"Unexpected response format: {result}")
            return "Error: Invalid response from translation service. Response: " + str(result)
            
    except requests.exceptions.HTTPError as e:
        logger.error(f"HTTP error: {e.response.text if e.response else str(e)}")
        return f"Error: Translation service error ({e.response.status_code if e.response else 'unknown'})"
    except requests.exceptions.Timeout:
        logger.error("Translation request timed out")
        return "Error: Translation service timeout"
    except requests.exceptions.RequestException as e:
        logger.error(f"Network error: {str(e)}")
        return "Error: Cannot connect to translation service"
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        return "Error: Translation failed"

def get_supported_languages() -> List[Dict[str, str]]:
    """Return the list of supported languages"""
    # Return fixed list of supported languages
    return [
        {'code': 'en', 'name': 'English'},
        {'code': 'es', 'name': 'Spanish'},
        {'code': 'fr', 'name': 'French'},
        {'code': 'de', 'name': 'German'},
        {'code': 'it', 'name': 'Italian'},
    ]

def transliterate_text(text: str, target_lang: str) -> str:
    """Return text as-is since we're not implementing transliteration yet"""
    return text

def check_translation_service() -> bool:
    """Check if the translation service is available"""
    try:
        session = requests.Session()
        response = session.get(
            "https://translate.argosopentech.com/languages",
            timeout=5,
            headers={'User-Agent': 'LanguageTranslationApp/1.0'}
        )
        response.raise_for_status()
        return True
    except Exception as e:
        logger.error(f"Translation service check failed: {str(e)}")
        return False

def translate_batch(texts: List[str], target_lang: str, source_lang: str = 'auto') -> List[str]:
    """Translate a batch of texts"""
    if not check_translation_service():
        return ["Error: Translation service is currently unavailable"] * len(texts)
    return [translate_text(text, target_lang, source_lang) for text in texts]