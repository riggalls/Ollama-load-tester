#!/bin/bash
# Ollama Configuration Test Runner for Unix/Linux/Mac

echo "===================================================================="
echo "Ollama Configuration Test Harness"
echo "===================================================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed or not in PATH"
    echo "Please install Python 3.7 or higher"
    exit 1
fi

# Check if requirements are installed
if ! python3 -c "import requests" &> /dev/null; then
    echo "Installing required packages..."
    pip3 install -r requirements.txt
    echo ""
fi

# Parse arguments
TEST_TYPE="${1:-behavioral}"
URL="${2:-http://localhost:11434}"

echo "Test Type: $TEST_TYPE"
echo "Ollama URL: $URL"
echo ""

case $TEST_TYPE in
    basic)
        echo "Running basic API query test..."
        python3 ollama_test_harness.py --url "$URL"
        ;;
    behavioral)
        echo "Running behavioral test..."
        python3 ollama_config_tester.py --url "$URL"
        ;;
    example)
        echo "Running examples..."
        python3 example_usage.py
        ;;
    *)
        echo "Unknown test type: $TEST_TYPE"
        echo "Usage: ./run_test.sh [basic|behavioral|example] [url]"
        echo "Example: ./run_test.sh behavioral http://localhost:11434"
        exit 1
        ;;
esac

echo ""

