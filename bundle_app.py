import os
import sys
import webbrowser
import threading
import time
import uvicorn
from fastapi.staticfiles import StaticFiles

# Add parent directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from backend.app import app

# Path to built Vite frontend static files
dist_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "dist"))

if os.path.exists(dist_dir):
    app.mount("/", StaticFiles(directory=dist_dir, html=True), name="frontend")

def open_browser():
    time.sleep(1.5)
    webbrowser.open("http://127.0.0.1:8000")

def main():
    print("==========================================================")
    print("           ClearCut Local - macOS Standalone App          ")
    print("==========================================================")
    print("[+] Starting backend server on http://127.0.0.1:8000 ...")
    
    threading.Thread(target=open_browser, daemon=True).start()
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")

if __name__ == "__main__":
    main()
