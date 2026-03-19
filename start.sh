#!/bin/bash

# Sharia Stock Screener - Quick Start Script

echo "🕌 Sharia Stock Screener - Setup and Start"
echo "=========================================="
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚙️  Creating .env file..."
    cp .env.example .env
    echo ""
    echo "⚠️  IMPORTANT: Please edit .env and add your ANTHROPIC_API_KEY"
    echo "   Get your API key from: https://console.anthropic.com/"
    echo ""
fi

# Run tests
echo "🧪 Running tests..."
pytest tests/ -v

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Tests passed!"
    echo ""
    
    # Start the server
    echo "🚀 Starting Sharia Stock Screener API..."
    echo ""
    echo "📖 API Documentation will be available at:"
    echo "   http://localhost:8000/docs"
    echo ""
    echo "Press Ctrl+C to stop the server"
    echo ""
    
    uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
else
    echo ""
    echo "❌ Tests failed. Please fix the errors before starting the server."
    exit 1
fi
