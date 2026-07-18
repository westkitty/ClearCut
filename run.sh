#!/usr/bin/env bash
set -e

echo "=== Starting ClearCut Local ==="

# Check virtual environment
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Running ./setup.sh..."
    ./setup.sh
fi

# Start FastAPI backend in background
echo "Starting FastAPI Backend on http://127.0.0.1:8000 ..."
./venv/bin/uvicorn backend.app:app --host 127.0.0.1 --port 8000 &
BACKEND_PID=$!

trap "kill $BACKEND_PID 2>/dev/null || true" EXIT

# Start Vite Frontend
echo "Starting Vite Frontend interface on http://localhost:3000 ..."
npm run dev
