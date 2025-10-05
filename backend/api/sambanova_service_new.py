import os
import requests
import logging
from requests.adapters import HTTPAdapter
from requests.packages.urllib3.util.retry import Retry

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- Environment and API Key --- #
SAMBANOVA_API_KEY = os.getenv("SAMBANOVA_API_KEY")
SAMBANOVA_API_URL = "https://api.sambanova.ai/v1/chat/completions"

# --- Language Mappings --- #
LANGUAGE_MAPPING = {
    "English": "en", "Spanish": "es", "French": "fr", "German": "de", "Japanese": "ja",
    "Italian": "it", "Russian": "ru", "Chinese": "zh", "Portuguese": "pt", "Korean": "ko",
    "Arabic": "ar", "Hindi": "hi"
}

def validate_api_key():
    """Validate that the API key is set"""
    if not SAMBANOVA_API_KEY:
        raise ValueError("SambaNova API key not found. Please set the SAMBANOVA_API_KEY environment variable.")

def get_language_code(language_name):
    """Get the language code for a given language name"""
    return LANGUAGE_MAPPING.get(language_name, language_name)

def get_supported_languages():
    """Return list of supported languages"""
    return [{"code": code, "name": name} for name, code in LANGUAGE_MAPPING.items()]

def create_translation_prompt(text, target_lang, source_lang="auto"):
    """Create a prompt for translation"""
    source_lang_name = next((name for name, code in LANGUAGE_MAPPING.items() if code == source_lang), source_lang)
    target_lang_name = next((name for name, code in LANGUAGE_MAPPING.items() if code == target_lang), target_lang)
    
    return [
        {
            "role": "system",
            "content": "You are a professional translator. Translate the text exactly as provided, maintaining the original meaning and style. Only return the translated text, with no explanations or additional text."
        },
        {
            "role": "user",
            "content": f"Translate this text from {source_lang_name} to {target_lang_name}: \"{text}\""
        }
    ]

def translate_text(text: str, target_lang: str, source_lang: str = "auto") -> str:
    """Translate text using SambaNova API"""
    try:
        validate_api_key()
        
        # Create session with retries
        session = requests.Session()
        retries = Retry(
            total=3,
            backoff_factor=0.3,
            status_forcelist=[429, 500, 502, 503, 504]
        )
        session.mount('https://', HTTPAdapter(max_retries=retries))
        
        # Create headers with API key
        headers = {
            "Authorization": f"Bearer {SAMBANOVA_API_KEY}",
            "Content-Type": "application/json"
        }
        
        # Create prompt for translation
        messages = create_translation_prompt(text, target_lang, source_lang)
        
        # Make API request
        response = session.post(
            SAMBANOVA_API_URL,
            headers=headers,
            json={
                "model": "sambanova/opt-6.7b",  # Using a suitable model for translation
                "messages": messages,
                "temperature": 0.3,  # Lower temperature for more consistent translations
                "max_tokens": 1000
            },
            timeout=30
        )
        
        response.raise_for_status()
        result = response.json()
        
        if "choices" in result and len(result["choices"]) > 0:
            translation = result["choices"][0]["message"]["content"].strip()
            translation = translation.strip('"')  # Remove any surrounding quotes
            return translation
        else:
            logger.error(f"Unexpected API response format: {result}")
            return "Error: Invalid response from translation service"
            
    except requests.exceptions.RequestException as e:
        logger.error(f"Translation request failed: {str(e)}")
        return f"Error: Translation service error - {str(e)}"
    except Exception as e:
        logger.error(f"Translation failed: {str(e)}")
        return f"Error: {str(e)}"

def check_translation_service() -> bool:
    """Check if the translation service is responsive"""
    try:
        validate_api_key()
        return True
    except Exception as e:
        logger.error(f"Translation service check failed: {str(e)}")
        return False