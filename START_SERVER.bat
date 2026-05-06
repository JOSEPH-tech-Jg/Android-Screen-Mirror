@echo off
REM Start the Android Screen Mirror Server
REM This script starts the Flask server on port 5000

echo.
echo ================================================
echo   Android Screen Mirror Server
echo ================================================
echo.
echo Starting server...
echo.

cd /d "%~dp0"

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org
    pause
    exit /b 1
)

REM Check if requirements are installed
python -c "import flask" >nul 2>&1
if errorlevel 1 (
    echo ERROR: Required packages not installed
    echo Running: pip install -r requirements.txt
    pip install -r requirements.txt
    if errorlevel 1 (
        echo Failed to install requirements
        pause
        exit /b 1
    )
)

REM Start the server
echo.
echo ================================================
echo Server is starting on http://localhost:5000
echo ================================================
echo.
echo 1. Open Android app on your phone
echo 2. Click "Connect to Server"
echo 3. Get your shareable link
echo 4. Open link in browser to view stream
echo.
echo Press Ctrl+C to stop the server
echo.

python server.py

if errorlevel 1 (
    echo.
    echo ERROR: Server failed to start
    echo Check the error message above
)

pause
