@echo off
echo ========================================
echo AI-Powered Teacher Assistant
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.10+ from python.org
    pause
    exit /b 1
)

echo [1/5] Checking Python installation...
python --version
echo.

echo [2/5] Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)
echo.

echo [3/5] Initializing database...
python database\db_manager.py
if errorlevel 1 (
    echo ERROR: Failed to initialize database
    pause
    exit /b 1
)
echo.

echo [4/5] Checking configuration...
if not exist ".env" (
    echo WARNING: .env file not found
    echo Creating .env from .env.example...
    copy .env.example .env
    echo.
    echo IMPORTANT: Please edit .env file and add your OpenAI API key
    echo Press any key to open .env file...
    pause >nul
    notepad .env
)
echo.

echo [5/5] Starting Flask server...
echo.
echo ========================================
echo Server will start at http://127.0.0.1:5000
echo Press Ctrl+C to stop the server
echo ========================================
echo.

python app.py

pause
