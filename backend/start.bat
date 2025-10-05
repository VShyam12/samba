@echo off
echo.
echo 🚀 Starting NovaTranslate Backend...
echo ================================================
echo.

REM Check if virtual environment is activated
if not defined VIRTUAL_ENV (
    echo 💡 Activating virtual environment...
    call ../.venv/Scripts/activate.bat
)

echo 📱 Frontend should be available at: http://localhost:5173
echo 🔌 API will be available at: http://localhost:5000
echo.
echo ================================================
echo.

REM Run the Flask application
python app.py

pause