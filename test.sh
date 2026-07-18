#!/usr/bin/env bash
set -e

echo "=== Running ClearCut Local Test Suite ==="
./venv/bin/pytest tests/test_backend.py -v
