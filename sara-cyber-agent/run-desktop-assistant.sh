#!/bin/bash
# Convenient runner script for Sara Desktop Voice Assistant

# Move to script directory
cd "$(dirname "$0")"

# Check if virtual environment exists
if [ -d ".venv" ]; then
    echo "Activating virtual environment..."
    source .venv/bin/activate
fi

# Run the voice assistant daemon
python3 -m apps.voice.main start
