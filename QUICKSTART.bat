@echo off
REM Quick Start Guide for Android Screen Mirror - Windows

echo ========================================
echo   Android Screen Mirror - Quick Start
echo ========================================
echo.

REM Check Python
echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo Python not found. Please install Python 3.8+
    pause
    exit /b 1
)

python --version
echo.

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

if errorlevel 1 (
    echo Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo Setup complete!
echo.
echo ========================================
echo   Next Steps:
echo ========================================
echo.
echo 1. START SERVER:
echo    python server.py
echo.
echo 2. CONNECT ANDROID DEVICE:
echo    - Run android_app.py on your phone
echo    - Click 'Connect to Server'
echo    - You'll get a shareable link
echo.
echo 3. VIEW ON COMPUTER:
echo    - Open the link in your browser
echo    - Or go to: http://localhost:5000/viewer
echo.
echo ========================================
echo.
pause
