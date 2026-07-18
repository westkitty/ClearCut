#!/usr/bin/env bash
set -e

echo "=== Setting up ClearCut Local ==="

# 1. Setup Python Virtual Environment
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
fi

echo "Installing Python dependencies..."
./venv/bin/pip install --upgrade pip
./venv/bin/pip install fastapi uvicorn pydantic python-multipart opencv-python pillow numpy torch torchvision scipy requests tqdm gitpython pytest

# 2. Setup Node.js Dependencies
echo "Installing Node.js dependencies..."
npm install

echo "Building frontend static assets..."
npm run build

echo "=== ClearCut Local Setup Complete! ==="
