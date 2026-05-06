#!/bin/bash
# Quick Start Guide for Android Screen Mirror

echo "========================================"
echo "  Android Screen Mirror - Quick Start"
echo "========================================"
echo ""

# Check Python
echo "✓ Checking Python installation..."
if ! command -v python &> /dev/null; then
    echo "✗ Python not found. Please install Python 3.8+"
    exit 1
fi

python --version
echo ""

# Install dependencies
echo "✓ Installing dependencies..."
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "✗ Failed to install dependencies"
    exit 1
fi

echo ""
echo "✓ Setup complete!"
echo ""
echo "========================================"
echo "  Next Steps:"
echo "========================================"
echo ""
echo "1. START SERVER:"
echo "   python server.py"
echo ""
echo "2. CONNECT ANDROID DEVICE:"
echo "   - Run android_app.py on your phone"
echo "   - Click 'Connect to Server'"
echo "   - You'll get a shareable link"
echo ""
echo "3. VIEW ON COMPUTER:"
echo "   - Open the link in your browser"
echo "   - Or go to: http://localhost:5000/viewer"
echo ""
echo "========================================"
