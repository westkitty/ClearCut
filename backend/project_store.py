import os
import json
import hashlib

APP_VERSION = "1.0.0"

def get_file_fingerprint(file_path: str) -> str:
    """Generates lightweight MD5 fingerprint for source file validation."""
    if not os.path.exists(file_path):
        return ""
    stat = os.stat(file_path)
    content = f"{file_path}:{stat.st_size}:{stat.st_mtime}".encode("utf-8")
    return hashlib.md5(content).hexdigest()

def save_project(project_path: str, data: dict) -> str:
    """Saves project settings to a .clearcut JSON file."""
    os.makedirs(os.path.dirname(os.path.abspath(project_path)), exist_ok=True)
    if os.path.exists(project_path):
        import shutil
        shutil.copyfile(project_path, project_path + ".bak")
    
    source_path = data.get("source_path", "")
    project_payload = {
        "version": APP_VERSION,
        "source_path": source_path,
        "source_fingerprint": get_file_fingerprint(source_path) if source_path else "",
        "mode": data.get("mode", "human"),
        "model": data.get("model", "rvm_mobilenetv3"),
        "positive_points": data.get("positive_points", []),
        "negative_points": data.get("negative_points", []),
        "selection_box": data.get("selection_box", None),
        "correction_keyframes": data.get("correction_keyframes", []),
        "preview_range": data.get("preview_range", [0.0, 5.0]),
        "mask_settings": data.get("mask_settings", {
            "threshold": 0.0,
            "contraction_expansion": 0,
            "feather": 2,
            "temporal_smoothing": 0.3,
            "fill_holes": False,
            "remove_isolated": False
        }),
        "bg_settings": data.get("bg_settings", {
            "mode": "transparent",
            "color": [0, 255, 0],
            "image_path": None,
            "blur_radius": 21
        }),
        "export_settings": data.get("export_settings", {
            "export_type": "mp4",
            "preserve_audio": True
        })
    }
    
    with open(project_path, "w") as f:
        json.dump(project_payload, f, indent=2)
        
    return project_path

def load_project(project_path: str) -> dict:
    """Loads a .clearcut project file and validates source video presence."""
    if not os.path.exists(project_path):
        raise FileNotFoundError(f"Project file not found: {project_path}")
        
    with open(project_path, "r") as f:
        payload = json.load(f)
        
    source_path = payload.get("source_path", "")
    source_exists = os.path.exists(source_path) if source_path else False
    
    payload["source_exists"] = source_exists
    if source_exists:
        current_fp = get_file_fingerprint(source_path)
        payload["source_fingerprint_matches"] = (current_fp == payload.get("source_fingerprint"))
    else:
        payload["source_fingerprint_matches"] = False
        
    return payload
