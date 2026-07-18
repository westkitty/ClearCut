#!/usr/bin/env bash
set -e

echo "=== Running ClearCut Local End-to-End Smoke Test ==="
./venv/bin/python scripts/smoke_test.py
