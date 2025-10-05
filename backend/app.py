from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
import os
import logging
from datetime import datetime
import traceback

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,  # Set to DEBUG to capture all logs
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('logs/backend.log')
    ]
)

# Load environment variables from .env file
load_dotenv(override=True)

# Import SambaNova service functions
from api.sambanova_service import (
    translate_text, get_supported_languages, check_translation_service,
    validate_api_key, transcribe_speech
)

# Get logger for this module
logger = logging.getLogger(__name__)

flask_app = Flask(__name__)
flask_app.config['JSON_SORT_KEYS'] = False

# Set Flask's logger to use our configured logger
flask_app.logger.handlers = logger.handlers
flask_app.logger.setLevel(logger.level)

# Enable CORS for all origins during development
CORS(flask_app, resources={r"/*": {"origins": "*"}}, supports_credentials=True)

# Configure routes
@flask_app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint for monitoring"""
    translation_service_ready = check_translation_service()
    status = 'healthy' if translation_service_ready else 'degraded'
    
    return jsonify({
        'status': status,
        'timestamp': datetime.utcnow().isoformat(),
        'service': 'Translation API',
        'version': '1.0.0',
        'translation_service': 'ready' if translation_service_ready else 'not_ready'
    })

@flask_app.route('/test-translate', methods=['GET'])
def test_translate():
    """Test translation endpoint"""
    print("=== TEST_TRANSLATE ENDPOINT CALLED ===")
    logger.info("=== TEST_TRANSLATE ENDPOINT CALLED ===")
    logger.warning("=== TEST_TRANSLATE ENDPOINT CALLED ===")
    logger.error("=== TEST_TRANSLATE ENDPOINT CALLED ===")
    
    try:
        print("About to call translate_text function")
        logger.info("About to call translate_text function")
        result = translate_text('Hello', 'es', 'en')  # text, target_lang, source_lang
        print(f"translate_text returned: {result}")
        logger.info(f"translate_text returned: {result}")
        return jsonify({
            'success': True,
            'original': 'Hello',
            'translation': result,
            'timestamp': datetime.utcnow().isoformat()
        })
    except Exception as e:
        print(f"Test translation failed: {str(e)}")
        logger.error(f"Test translation failed: {str(e)}")
        logger.error(f"Exception type: {type(e).__name__}")
        logger.error(f"Exception details: {str(e)}")
        logger.error(f"Exception traceback: {traceback.format_exc()}")
        return jsonify({
            'success': False,
            'error': str(e),
            'error_type': type(e).__name__
        }), 500

@flask_app.route('/languages', methods=['GET'])
def languages():
    """Return the list of supported languages"""
    try:
        languages = get_supported_languages()
        logger.info(f"Supported languages fetched: {languages}")
        return jsonify(languages)
    except Exception as e:
        logger.error(f"Error fetching supported languages: {str(e)}")
        return jsonify({
            'error': 'Internal server error',
            'message': 'Could not fetch supported languages.'
        }), 500

@flask_app.route('/translate', methods=['POST'])
def translate():
    """Translates text from source language to target language using SambaNova API"""
    logger.info("Received request to /translate")

    if not check_translation_service():
        logger.error("Translation service check failed - service not ready")
        return jsonify({
            'error': 'Service unavailable',
            'message': 'Translation service is currently unavailable. Please try again later.'
        }), 503

    try:
        logger.info("Parsing request data...")
        data = request.get_json()
        logger.info(f"Request data: {data}")
        
        text = data.get('text')
        source_lang = data.get('source_lang')
        target_lang = data.get('target_lang')

        if not all([text, source_lang, target_lang]):
            logger.warning("Missing required fields for translation")
            return jsonify({
                'error': 'Missing data',
                'message': 'Required fields: text, source_lang, target_lang'
            }), 400

        logger.info(f"Calling translate_text with: text='{text[:50]}...', target_lang={target_lang}, source_lang={source_lang}")
        translated_text = translate_text(text, target_lang, source_lang)
        logger.info(f"translate_text returned: {translated_text}")

        if translated_text.startswith('Error:'):
            logger.error(f"Translation failed: {translated_text}")
            return jsonify({
                'error': 'Translation failed',
                'message': translated_text
            }), 500
            
        # Check if translated_text is a dictionary (from LibreTranslate response)
        if isinstance(translated_text, dict) and 'translatedText' in translated_text:
            translated_text = translated_text['translatedText']

        logger.info(f"Translation successful. Translated text length: {len(translated_text)}")

        return jsonify({
            'translation': translated_text,
            'timestamp': datetime.utcnow().isoformat()
        })

    except Exception as e:
        logger.error(f"Unexpected error during translation: {str(e)}")
        logger.error(f"Error type: {type(e).__name__}")
        logger.error(traceback.format_exc())
        return jsonify({
            'error': 'Internal server error',
            'message': 'An unexpected error occurred during translation. Please try again later.'
        }), 500

@flask_app.route('/transcribe', methods=['POST'])
def transcribe():
    """Transcribe audio to text using SambaNova API"""
    logger.info("Received request to /transcribe")

    if not check_translation_service():
        return jsonify({
            'error': 'Service unavailable',
            'message': 'Transcription service is currently unavailable. Please try again later.'
        }), 503

    try:
        if 'audio' not in request.files:
            logger.warning("No audio file provided in /transcribe request")
            return jsonify({
                'error': 'No file provided',
                'message': 'Request must contain an audio file'
            }), 400

        audio_file = request.files['audio']
        if audio_file.filename == '':
            logger.warning("Empty audio file provided in /transcribe request")
            return jsonify({
                'error': 'Empty file',
                'message': 'Audio file cannot be empty'
            }), 400

        # Save the audio file temporarily
        temp_audio_path = os.path.join('temp', audio_file.filename)
        os.makedirs('temp', exist_ok=True)
        audio_file.save(temp_audio_path)

        transcribed_text = transcribe_speech(temp_audio_path)

        # Clean up temporary file
        os.remove(temp_audio_path)

        if transcribed_text.startswith('Error:'):
            logger.error(f"Transcription failed: {transcribed_text}")
            return jsonify({
                'error': 'Transcription failed',
                'message': transcribed_text
            }), 500

        logger.info(f"Transcription successful. Transcribed text length: {len(transcribed_text)}")

        return jsonify({
            'transcription': transcribed_text,
            'timestamp': datetime.utcnow().isoformat()
        })

    except Exception as e:
        logger.error(f"Unexpected error during transcription: {str(e)}")
        logger.error(traceback.format_exc())
        return jsonify({
            'error': 'Internal server error',
            'message': 'An unexpected error occurred during transcription. Please try again later.'
        }), 500

@flask_app.errorhandler(429)
def ratelimit_handler(e):
    """Handle rate limit exceeded errors"""
    return jsonify({
        'error': 'Rate limit exceeded',
        'message': 'Too many requests. Please try again later.',
        'retry_after': e.retry_after
    }), 429

@flask_app.errorhandler(404)
def not_found(e):
    """Handle 404 errors"""
    return jsonify({
        'error': 'Not found',
        'message': 'The requested resource was not found'
    }), 404

@flask_app.errorhandler(500)
def internal_error(e):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {str(e)}")
    return jsonify({
        'error': 'Internal server error',
        'message': 'An unexpected error occurred. Please try again later.'
    }), 500

# Debug endpoints for troubleshooting
@flask_app.route('/debug/env', methods=['GET'])
def debug_env():
    """Debug endpoint to check environment variables"""
    return jsonify({
        'SAMBANOVA_API_KEY_present': bool(os.getenv('SAMBANOVA_API_KEY')),
        'SAMBANOVA_API_URL': os.getenv('SAMBANOVA_API_URL'),
        'SAMBANOVA_AUDIO_API_URL': os.getenv('SAMBANOVA_AUDIO_API_URL'),
        'cwd': os.getcwd(),
        'env_file_exists': os.path.exists('.env')
    })

@flask_app.route('/debug/test-api-key', methods=['GET'])
def test_api_key():
    """Test the API key validation"""
    try:
        from api.sambanova_service import validate_api_key
        validate_api_key()
        return jsonify({'status': 'success', 'message': 'API key is valid'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

if __name__ == '__main__':
    port = 5000  # Use fixed port
    debug = True  # Enable debug mode for better error reporting
    
    logger.info(f"Starting Translation API on port {port}")
    print(f"\nServer running at http://localhost:{port}")
    print("Press CTRL+C to quit")
    
    # Add file handler for logging
    file_handler = logging.FileHandler('logs/backend.log')
    file_formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)
    
    # Start the server with better error handling
    try:
        flask_app.run(port=port, host='localhost', debug=debug)
    except Exception as e:
        logger.error(f"Failed to start server: {str(e)}")
        raise