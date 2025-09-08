#!/bin/bash
#
# TTS Storytelling Application - Virtual Environment Activation (Unix/Linux/macOS)
#
# Activates the Python virtual environment and installs dependencies.
# This script should be run before starting the TTS services.
# Compatible with Python 3.8-3.10 (uses system Python version).

set -e  # Exit on any error

# Script configuration
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_PATH="$PROJECT_ROOT/venv"

echo "🎙️ TTS Storytelling - Virtual Environment Activation"
echo "============================================================"

# Change to project root
cd "$PROJECT_ROOT"
echo "Working directory: $PROJECT_ROOT"

# Check Python version and compatibility
echo "Checking Python version and compatibility..."
if python --version >/dev/null 2>&1; then
    PYTHON_VERSION=$(python --version 2>&1)
    echo "Python version: $PYTHON_VERSION"
    
    # Check if Python version is compatible (3.8-3.10)
    if echo "$PYTHON_VERSION" | grep -q "Python 3\.[89]\|Python 3\.10"; then
        echo "✓ Python version is compatible (3.8-3.10)"
    else
        echo "⚠️ Warning: Python version may not be fully compatible"
        echo "   Recommended: Python 3.8-3.10"
    fi
else
    echo "❌ Python not found or not accessible"
    exit 1
fi

# Check if virtual environment exists
if [[ -f "$VENV_PATH/bin/activate" ]]; then
    echo "✓ Virtual environment found"
else
    echo "Creating virtual environment..."
    if python -m venv venv; then
        echo "✓ Virtual environment created successfully"
    else
        echo "❌ Failed to create virtual environment"
        exit 1
    fi
fi

# Activate virtual environment
echo "Activating virtual environment..."
if source "$VENV_PATH/bin/activate"; then
    echo "✓ Virtual environment activated successfully"
else
    echo "❌ Failed to activate virtual environment"
    exit 1
fi

# Install dependencies
echo "Installing/updating dependencies..."
if python -m pip install --upgrade pip && python -m pip install -r requirements.txt; then
    echo "✓ Dependencies installed/updated successfully"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi

# Test core functionality
echo "Testing core functionality..."
if python -c "from src.tts_storytelling.main import TTSStorytellingApp; print('✓ TTS Application imported successfully')" 2>/dev/null; then
    echo "✓ Core functionality test passed"
else
    echo "⚠️ Core functionality test failed"
fi

echo "🎉 Virtual Environment Setup Complete!"
echo ""
echo "Next steps:"
echo "1. To start TTS application: ./start_app.sh"
echo "2. To run tests: python tests/run_all_tests.py"
echo "3. To deactivate: deactivate"
echo ""
echo "Virtual environment is now active and ready to use!"
