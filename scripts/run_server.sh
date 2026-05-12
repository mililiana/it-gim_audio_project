#!/bin/bash
# Start the MoodMelody API server
# Usage: bash scripts/run_server.sh

set -e

cd "$(dirname "$0")/.."

echo "Starting MoodMelody API..."
echo "Docs will be at: http://localhost:8000/docs"

uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload
