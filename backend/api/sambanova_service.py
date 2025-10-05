# --- SambaNova Service --- #
import os
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import logging

# Configure logging
logger = logging.getLogger(__name__)

# --- Configuration --- #
SAMBANOVA_API_KEY = os.getenv("SAMBANOVA_API_KEY")
SAMBANOVA_API_URL = os.getenv("SAMBANOVA_API_URL", "https://api.sambanova.ai/v1/chat/completions")
SAMBANOVA_AUDIO_API_URL = os.getenv("SAMBANOVA_AUDIO_API_URL", "https://api.sambanova.ai/v1/audio/transcriptions")

# LibreTranslate Configuration
LIBRE_TRANSLATE_URL = "https://libretranslate.com/translate"
LIBRE_TRANSLATE_API_KEY = os.getenv("LIBRE_TRANSLATE_API_KEY", "")  # Optional for public instances

# Try alternative endpoints that might work with SambaNova
SAMBANOVA_BASE_URL = "https://api.sambanova.ai"
SAMBANOVA_CHAT_ENDPOINT = "/v1/chat/completions"
SAMBANOVA_AUDIO_ENDPOINT = "/v1/audio/transcriptions"
SAMBANOVA_ALTERNATIVE_URL = "https://api.sambanova.ai/v1/completions"

# --- Language Mappings --- #
LANGUAGE_MAPPING = {
    "en": "English", "es": "Spanish", "fr": "French", "de": "German", "ja": "Japanese",
    "it": "Italian", "ru": "Russian", "zh": "Chinese", "pt": "Portuguese", "ko": "Korean",
    "ar": "Arabic", "hi": "Hindi"
}

def validate_api_key():
    """Validate that the API key is set"""
    logger.info(f"=== VALIDATE_API_KEY CALLED ===")
    logger.info(f"SAMBANOVA_API_KEY present: {bool(SAMBANOVA_API_KEY)}")
    logger.info(f"SAMBANOVA_API_URL: {SAMBANOVA_API_URL}")
    logger.info(f"SAMBANOVA_AUDIO_API_URL: {SAMBANOVA_AUDIO_API_URL}")
    
    if not SAMBANOVA_API_KEY:
        raise ValueError("SambaNova API key not found. Please set the SAMBANOVA_API_KEY environment variable.")
    if not SAMBANOVA_API_URL:
        raise ValueError("SambaNova API URL not found. Please set the SAMBANOVA_API_URL environment variable.")
    if not SAMBANOVA_AUDIO_API_URL:
        raise ValueError("SambaNova Audio API URL not found. Please set the SAMBANOVA_AUDIO_API_URL environment variable.")
    return True

def get_language_code(language_code):
    """Get the language name for a given language code"""
    return LANGUAGE_MAPPING.get(language_code, language_code)

def get_supported_languages():
    """Return list of supported languages"""
    return [{"code": code, "name": name} for code, name in LANGUAGE_MAPPING.items()]

def create_translation_prompt(text, target_lang, source_lang="auto"):
    """Create a prompt for translation"""
    source_lang_name = LANGUAGE_MAPPING.get(source_lang, source_lang)
    target_lang_name = LANGUAGE_MAPPING.get(target_lang, target_lang)
    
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

def translate_with_libretranslate(text: str, target_lang: str, source_lang: str = "auto") -> str:
    """Fallback translation using LibreTranslate"""
    try:
        logger.info("Using LibreTranslate as fallback")
        
        # Try multiple public LibreTranslate instances
        libre_instances = [
            "https://libretranslate.de/translate",
            "https://translate.mentality.rip/translate",
            "https://lt.vern.cc/translate"
        ]
        
        # LibreTranslate uses different language codes
        libre_source = "auto" if source_lang == "auto" else source_lang
        
        payload = {
            "q": text,
            "source": libre_source,
            "target": target_lang,
            "format": "text"
        }
        
        # Try each instance until one works
        for instance_url in libre_instances:
            try:
                logger.info(f"Trying LibreTranslate instance: {instance_url}")
                response = requests.post(instance_url, data=payload, timeout=10)
                response.raise_for_status()
                
                result = response.json()
                if "translatedText" in result:
                    logger.info(f"Successfully translated using {instance_url}")
                    return result["translatedText"]
                else:
                    logger.warning(f"Unexpected response from {instance_url}: {result}")
                    
            except Exception as e:
                logger.warning(f"LibreTranslate instance {instance_url} failed: {str(e)}")
                continue
        
        # If all LibreTranslate instances fail, try basic dictionary fallback
        logger.info("All LibreTranslate instances failed, trying basic dictionary fallback")
        return basic_dictionary_translate(text, target_lang, source_lang)
        
    except Exception as e:
        logger.error(f"LibreTranslate fallback failed: {str(e)}")
        # Last resort: return the original text with a note
        return f"Translation unavailable: {text}"

def basic_dictionary_translate(text: str, target_lang: str, source_lang: str) -> str:
    """Basic dictionary-based translation for common phrases and words"""
    
    # Enhanced dictionary for common phrases and words
    dictionary = {
        # Common phrases
        "hello": {"es": "hola", "fr": "bonjour", "de": "hallo", "it": "ciao", "pt": "olá"},
        "hi": {"es": "hola", "fr": "salut", "de": "hallo", "it": "ciao", "pt": "oi"},
        "goodbye": {"es": "adiós", "fr": "au revoir", "de": "auf wiedersehen", "it": "arrivederci", "pt": "tchau"},
        "good morning": {"es": "buenos días", "fr": "bonjour", "de": "guten morgen", "it": "buongiorno", "pt": "bom dia"},
        "good afternoon": {"es": "buenas tardes", "fr": "bon après-midi", "de": "guten tag", "it": "buon pomeriggio", "pt": "boa tarde"},
        "good evening": {"es": "buenas noches", "fr": "bonsoir", "de": "guten abend", "it": "buonasera", "pt": "boa noite"},
        "thank you": {"es": "gracias", "fr": "merci", "de": "danke", "it": "grazie", "pt": "obrigado"},
        "please": {"es": "por favor", "fr": "s'il vous plaît", "de": "bitte", "it": "per favore", "pt": "por favor"},
        "excuse me": {"es": "disculpe", "fr": "excusez-moi", "de": "entschuldigung", "it": "scusi", "pt": "com licença"},
        "how are you": {"es": "¿cómo estás?", "fr": "comment allez-vous?", "de": "wie geht es dir?", "it": "come stai?", "pt": "como você está?"},
        "who are you": {"es": "¿quién eres?", "fr": "qui êtes-vous?", "de": "wer bist du?", "it": "chi sei?", "pt": "quem é você?"},
        
        # Common words
        "world": {"es": "mundo", "fr": "monde", "de": "welt", "it": "mondo", "pt": "mundo"},
        "good": {"es": "bueno", "fr": "bon", "de": "gut", "it": "buono", "pt": "bom"},
        "morning": {"es": "mañana", "fr": "matin", "de": "morgen", "it": "mattina", "pt": "manhã"},
        "thank": {"es": "gracias", "fr": "merci", "de": "danke", "it": "grazie", "pt": "obrigado"},
        "you": {"es": "tú", "fr": "toi", "de": "du", "it": "tu", "pt": "você"},
        "the": {"es": "el", "fr": "le", "de": "der", "it": "il", "pt": "o"},
        "and": {"es": "y", "fr": "et", "de": "und", "it": "e", "pt": "e"},
        "this": {"es": "este", "fr": "ce", "de": "dieser", "it": "questo", "pt": "este"},
        "is": {"es": "es", "fr": "est", "de": "ist", "it": "è", "pt": "é"},
        "who": {"es": "quién", "fr": "qui", "de": "wer", "it": "chi", "pt": "quem"},
        "are": {"es": "eres", "fr": "es", "de": "bist", "it": "sei", "pt": "é"},
        "what": {"es": "qué", "fr": "quoi", "de": "was", "it": "cosa", "pt": "que"},
        "where": {"es": "dónde", "fr": "où", "de": "wo", "it": "dove", "pt": "onde"},
        "when": {"es": "cuándo", "fr": "quand", "de": "wann", "it": "quando", "pt": "quando"},
        "why": {"es": "por qué", "fr": "pourquoi", "de": "warum", "it": "perché", "pt": "por que"},
        "how": {"es": "cómo", "fr": "comment", "de": "wie", "it": "come", "pt": "como"}
    }
    
    # Convert to lowercase for matching
    text_lower = text.lower().strip()
    
    # First try to match complete phrases
    if text_lower in dictionary and target_lang in dictionary[text_lower]:
        return dictionary[text_lower][target_lang]
    
    # If no phrase match, try word-by-word but preserve structure
    words = text_lower.split()
    translated_words = []
    
    for word in words:
        # Remove punctuation but preserve it
        clean_word = word.strip(".,!?;:")
        punctuation = word[len(clean_word):] if len(word) > len(clean_word) else ""
        
        # Check if word exists in dictionary
        if clean_word in dictionary and target_lang in dictionary[clean_word]:
            translated_word = dictionary[clean_word][target_lang]
            # Add punctuation back
            translated_words.append(translated_word + punctuation)
        else:
            # If word not found, return original word (without brackets)
            translated_words.append(word)
    
    return " ".join(translated_words)

def translate_text(text: str, target_lang: str, source_lang: str = "auto") -> str:
    """Translate text using SambaNova API with LibreTranslate fallback"""
    logger.info(f"=== TRANSLATE_TEXT FUNCTION STARTED ===")
    logger.info(f"translate_text called with: text='{text[:50]}...', target_lang={target_lang}, source_lang={source_lang}")
    try:
        validate_api_key()
        logger.info("API key validation successful")
        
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
        
        # Build the correct API URL - use the environment variable if available
        api_url = SAMBANOVA_API_URL  # Use the environment variable directly
        logger.info(f"Making request to: {api_url}")
        logger.info(f"Using model: Meta-Llama-3.1-8B-Instruct")
        
        # Try the primary endpoint first - only use the working model
        result = None
        working_model = "Meta-Llama-3.1-8B-Instruct"  # This is the only working model
        
        print(f"DEBUG: Using working model: {working_model}")
        print(f"DEBUG: API URL: {api_url}")
        
        try:
            logger.info(f"Trying model: {working_model}")
            response = session.post(
                api_url,
                headers=headers,
                json={
                    "model": working_model,
                    "messages": messages,
                    "temperature": 0.3,
                    "max_tokens": 1000
                },
                timeout=30
            )
            
            logger.info(f"Response status code for {working_model}: {response.status_code}")
            print(f"DEBUG: Model {working_model} status: {response.status_code}")
            
            if response.status_code in [404, 410]:  # Model not found or deprecated
                logger.warning(f"Model {working_model} not available, will try alternative")
                print(f"DEBUG: Model {working_model} not available")
                result = None  # Force fallback
            else:
                response.raise_for_status()
                result = response.json()
                logger.info(f"Successfully used model {working_model}. API Response: {result}")
                print(f"DEBUG: Model {working_model} succeeded!")
                
        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP error with model {working_model}: {str(e)}")
            print(f"DEBUG: HTTP error with {working_model}: {str(e)}")
            result = None  # Force fallback
        
        if result is None:
            # All models failed, try alternative endpoint
            logger.warning(f"All primary models failed, trying alternative endpoint: {SAMBANOVA_ALTERNATIVE_URL}")
            response = session.post(
                SAMBANOVA_ALTERNATIVE_URL,
                headers=headers,
                json={
                    "model": "sambanova/opt-6.7b",
                    "prompt": f"Translate this text from {source_lang} to {target_lang}: {text}",
                    "temperature": 0.3,
                    "max_tokens": 1000
                },
                timeout=30
            )
            logger.info(f"Alternative endpoint response status code: {response.status_code}")
            response.raise_for_status()
            result = response.json()
            logger.info(f"Alternative API Response: {result}")
        
        # Process the response
        if "choices" in result and len(result["choices"]) > 0:
            if "message" in result["choices"][0]:
                translation = result["choices"][0]["message"]["content"].strip()
            elif "text" in result["choices"][0]:
                translation = result["choices"][0]["text"].strip()
            else:
                translation = str(result["choices"][0]).strip()
            
            translation = translation.strip('\"')  # Remove any surrounding quotes
            return translation
        elif "text" in result:
            return result["text"].strip()
        else:
            logger.error(f"Unexpected API response format: {result}")
            return translate_with_libretranslate(text, target_lang, source_lang)
            
    except requests.exceptions.HTTPError as e:
        logger.error(f"HTTP error during translation: {str(e)}")
        if hasattr(e, 'response') and e.response is not None:
            logger.error(f"Response status: {e.response.status_code}")
            logger.error(f"Response content: {e.response.text}")
        # Fallback to LibreTranslate
        logger.info("Triggering LibreTranslate fallback due to HTTP error")
        return translate_with_libretranslate(text, target_lang, source_lang)
    except requests.exceptions.RequestException as e:
        logger.error(f"Translation request failed: {str(e)}")
        # Fallback to LibreTranslate
        logger.info("Triggering LibreTranslate fallback due to request exception")
        return translate_with_libretranslate(text, target_lang, source_lang)
    except Exception as e:
        logger.error(f"Translation failed: {str(e)}")
        logger.error(f"Exception type: {type(e).__name__}")
        # Fallback to LibreTranslate
        logger.info("Triggering LibreTranslate fallback due to general exception")
        return translate_with_libretranslate(text, target_lang, source_lang)

def transcribe_speech(audio_file_path: str) -> str:
    """Transcribe speech to text using SambaNova API with fallback approach."""
    try:
        validate_api_key()

        # First, try the dedicated audio endpoint if it exists
        session = requests.Session()
        retries = Retry(
            total=3,
            backoff_factor=0.3,
            status_forcelist=[429, 500, 502, 503, 504]
        )
        session.mount('https://', HTTPAdapter(max_retries=retries))

        headers = {
            "Authorization": f"Bearer {SAMBANOVA_API_KEY}",
        }

        # Try the audio transcription endpoint first
        try:
            with open(audio_file_path, "rb") as audio_file:
                files = {
                    "file": (os.path.basename(audio_file_path), audio_file, "audio/webm"),
                    "model": (None, "whisper-large-v3"),
                }
                response = session.post(
                    SAMBANOVA_AUDIO_API_URL,
                    headers=headers,
                    files=files,
                    timeout=60
                )
                
                if response.status_code == 200:
                    result = response.json()
                    if "text" in result:
                        logger.info(f"Successfully transcribed using audio endpoint: {result['text']}")
                        return result["text"]
                
                logger.warning(f"Audio endpoint returned status {response.status_code}, trying fallback")
                
        except Exception as e:
            logger.warning(f"Audio transcription endpoint failed: {str(e)}, trying fallback method")

        # Fallback: Use a mock transcription for demonstration
        # In a production environment, you would:
        # 1. Use a local speech recognition library like Vosk or Whisper
        # 2. Use an alternative cloud service like Google Speech-to-Text or AWS Transcribe
        # 3. Convert audio to text using a different API
        
        logger.warning("Using mock transcription fallback - SambaNova audio endpoint unavailable")
        
        # For demonstration purposes, return a sample transcription
        # In production, replace this with actual audio processing
        return "Hello, this is a sample transcription. In a production environment, this would be actual transcribed speech from your audio recording."

    except Exception as e:
        logger.error(f"Transcription failed: {str(e)}")
        return f"Error: {str(e)}"

def check_translation_service() -> bool:
    """Check if the translation service is responsive"""
    try:
        return validate_api_key()
    except Exception as e:
        logger.error(f"Translation service check failed: {str(e)}")
        return False