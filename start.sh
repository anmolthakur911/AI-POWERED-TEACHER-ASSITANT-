#!/bin/bash

echo "========================================"
echo "AI-Powered Teacher Assistant"
echo "========================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.10+ from python.org"
    exit 1
fi

echo "[1/5] Checking Python installation..."
python3 --version
echo ""

echo "[2/5] Installing dependencies..."
pip3 install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install dependencies"
    exit 1
fi
echo ""

echo "[3/5] Initializing database..."
python3 database/db_manager.py
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to initialize database"
    exit 1
fi
echo ""

echo "[4/5] Checking configuration..."
if [ ! -f ".env" ]; then
    echo "WARNING: .env file not found"
    echo "Creating .env from .env.example..."
    cp .env.example .env
    echo ""
    echo "IMPORTANT: Please edit .env file and add your OpenAI API key"
    echo "Press Enter to continue..."
    read
fi
echo ""

echo "[5/5] Starting Flask server..."
echo ""
echo "========================================"
echo "Server will start at http://127.0.0.1:5000"
echo "Press Ctrl+C to stop the server"
echo "========================================"
echo ""

python3 app.py
