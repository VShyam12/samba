# Add this to app.py temporarily to debug environment variables

from flask import Flask, jsonify
import os

def add_debug_routes(app):
    @app.route('/debug/env', methods=['GET'])
    def debug_env():
        """Debug endpoint to check environment variables"""
        return jsonify({
            'SAMBANOVA_API_KEY_present': bool(os.getenv('SAMBANOVA_API_KEY')),
            'SAMBANOVA_API_URL': os.getenv('SAMBANOVA_API_URL'),
            'SAMBANOVA_AUDIO_API_URL': os.getenv('SAMBANOVA_AUDIO_API_URL'),
            'cwd': os.getcwd(),
            'env_file_exists': os.path.exists('.env')
        })
    
    @app.route('/debug/test-api-key', methods=['GET'])
    def test_api_key():
        """Test the API key validation"""
        try:
            from api.sambanova_service import validate_api_key
            validate_api_key()
            return jsonify({'status': 'success', 'message': 'API key is valid'})
        except Exception as e:
            return jsonify({'status': 'error', 'message': str(e)}), 500
    
    return app