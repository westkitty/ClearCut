#!/usr/bin/env bash

echo "=== Cleaning ClearCut Local Temporary Files & Caches ==="
rm -rf workspace/previews/*
rm -rf workspace/uploads/*
rm -rf outputs/smoke_test/*
rm -rf outputs/compatibility_test/*
rm -rf __pycache__ backend/__pycache__ tests/__pycache__
echo "Temporary files cleaned successfully."
