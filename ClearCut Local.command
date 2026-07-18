#!/usr/bin/env bash
cd "$(dirname "$0")"

echo "=========================================================="
echo "               ClearCut Local - macOS Launcher            "
echo "=========================================================="
echo "Local-first AI Video Background Removal & Matting App"
echo ""

if [ ! -d "venv" ]; then
    echo "[!] Virtual environment not detected. Running initial setup..."
    ./setup.sh
fi

echo "[+] Starting ClearCut Local FastAPI Backend on http://127.0.0.1:8000 ..."
./venv/bin/uvicorn backend.app:app --host 127.0.0.1 --port 8000 &
BACKEND_PID=$!

trap "kill $BACKEND_PID 2>/dev/null || true" EXIT

sleep 2

echo "[+] Opening browser on http://localhost:3000 ..."
open "http://localhost:3000" || true

echo "[+] Starting Vite Web UI Server..."
npm run dev

wait
