#!/bin/bash

# Run tests for Sharia Stock Screener

echo "🧪 Running Sharia Stock Screener Tests"
echo "======================================"
echo ""

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Run pytest with verbose output
pytest tests/ -v --tb=short

# Check result
if [ $? -eq 0 ]; then
    echo ""
    echo "✅ All tests passed!"
else
    echo ""
    echo "❌ Some tests failed. Please review the output above."
    exit 1
fi
