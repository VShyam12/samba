#!/usr/bin/env python3
"""
Startup script for NovaTranslate Backend
"""

import os
import sys
import logging
from pathlib import Path
from dotenv import load_dotenv
load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / '.env')

def setup_logging():
    """Configure logging for the application"""
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    log_file = log_dir / "backend.log"

    # Create file handler with UTF-8 encoding
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))

    # Create stream handler with UTF-8 encoding
    stream_handler = logging.StreamHandler(sys.stdout)
    stream_handler.setLevel(logging.INFO)
    stream_handler.setFormatter(logging.Formatter('%(message)s')) # Simple format for console

    logging.basicConfig(
        level=logging.DEBUG,
        handlers=[
            file_handler,
            stream_handler
        ]
    )

    # Suppress verbose logging from libraries
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("werkzeug").setLevel(logging.WARNING)
    logging.getLogger("gunicorn").setLevel(logging.INFO)

def check_environment():
    """Check if required environment variables are set"""
    
    required_vars = ['SAMBANOVA_API_KEY', 'SAMBANOVA_API_URL']
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        logging.error("❌ Missing required environment variables:")
        for var in missing_vars:
            logging.error(f"   - {var}")
        logging.error("\n📝 Please create a .env file with your SambaNova API key and URL.")
        logging.error("   You can copy env.example to .env and fill in your values.")
        return False
    
    logging.info("✅ Environment variables configured correctly")
    return True

def main():
    """Main startup function"""
    setup_logging()
    logging.info("🚀 Starting NovaTranslate Backend...")
    logging.info("=" * 50)
    
    # Check if we're in the right directory
    if not Path("app.py").exists():
        logging.error("❌ Please run this script from the backend directory")
        sys.exit(1)
    
    # Check environment
    if not check_environment():
        sys.exit(1)
    
    # Disable ChromaDB analytics
    os.environ['CHROMA_ANALYTICS'] = 'False'
    
    logging.info("\n🔧 Starting Flask application...")
    logging.info("📱 Frontend should be available at: http://localhost:5173")
    logging.info("🔌 API will be available at: http://localhost:5000")
    logging.info("=" * 50)
    
    # Import and run the app
    try:
        from app import flask_app
        # Use Gunicorn for a more production-like environment
        # gunicorn --bind 0.0.0.0:5000 --workers 4 --log-level debug "app:app"
        flask_app.run(debug=True, port=5000, host='0.0.0.0', use_reloader=False)
    except ImportError as e:
        logging.critical(f"❌ Failed to import app: {e}")
        logging.critical("💡 Make sure you have installed all dependencies:")
        logging.critical("   pip install -r requirements.txt")
        sys.exit(1)
    except Exception as e:
        logging.critical(f"❌ Failed to start app: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()