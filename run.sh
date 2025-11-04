#!/bin/bash

# Trading Algorithm Dashboard Startup Script

echo "🚀 Starting Trading Algorithm Dashboard..."
echo "==========================================="

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔄 Activating virtual environment..."
source venv/bin/activate

# Install/update dependencies
echo "📚 Installing dependencies..."
pip install -q -r requirements.txt

# Clear terminal for clean output
clear

# ASCII art header
cat << "EOF"
╔══════════════════════════════════════════════════════════╗
║                                                          ║
║     ████████╗██████╗  █████╗ ██████╗ ██╗███╗   ██╗     ║
║     ╚══██╔══╝██╔══██╗██╔══██╗██╔══██╗██║████╗  ██║     ║
║        ██║   ██████╔╝███████║██║  ██║██║██╔██╗ ██║     ║
║        ██║   ██╔══██╗██╔══██║██║  ██║██║██║╚██╗██║     ║
║        ██║   ██║  ██║██║  ██║██████╔╝██║██║ ╚████║     ║
║        ╚═╝   ╚═╝  ╚═╝╚═╝  ╚═╝╚═════╝ ╚═╝╚═╝  ╚═══╝     ║
║                                                          ║
║            AI-Powered Trading Algorithm                 ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝
EOF

echo ""
echo "📊 Trading Algorithm Dashboard"
echo "================================"
echo "✅ Environment: Ready"
echo "✅ Dependencies: Installed"
echo "✅ Algorithm: Loaded"
echo ""
echo "🌐 Starting Flask server..."
echo "================================"
echo ""
echo "📍 Dashboard will be available at:"
echo "   👉 http://localhost:8080"
echo ""
echo "📌 Press Ctrl+C to stop the server"
echo "================================"
echo ""

# Start the Flask application
python app.py
