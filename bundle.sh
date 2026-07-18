#!/usr/bin/env bash
set -e

echo "=== Building ClearCut Local macOS Standalone App Bundle ==="

# Set PyInstaller config & cache directory inside workspace to respect sandbox boundaries
export PYINSTALLER_CONFIG_DIR="$(pwd)/.pyinstaller"
mkdir -p "$PYINSTALLER_CONFIG_DIR"

# 1. Build frontend static web assets
echo "Building React static production bundle..."
npm run build

# 2. Run PyInstaller
echo "Packaging standalone macOS app bundle via PyInstaller..."
./venv/bin/pyinstaller --noconfirm "ClearCut Local.spec"

echo "=== Bundle Complete! ==="
echo "Output: dist/ClearCut Local.app"
