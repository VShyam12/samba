@echo off
echo.
echo 🚀 Starting NovaTranslate Application...
echo ================================================
echo.

REM Check if virtual environment is activated
if not defined VIRTUAL_ENV (
    echo 💡 Activating virtual environment...
    call .venv/Scripts/activate.bat
)

REM Start the backend server in a new window
start cmd /k "cd backend && python app.py"

REM Wait for backend to initialize
timeout /t 3 /nobreak > nul

REM Start the frontend server in the current window
cd frontend && npm run dev