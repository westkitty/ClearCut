import os
import json
import subprocess
from backend.ffmpeg_pipeline import probe_video

def verify_exported_artifact(output_path: str, expected_duration: float = None, expected_width: int = None, expected_height: int = None, require_audio: bool = False, require_alpha: bool = False) -> dict:
    """
    Automatically verifies an exported video or sequence file according to Section 11 export contract.
    Returns a verification report dict.
    """
    if not os.path.exists(output_path):
        return {
            "verified": False,
            "error": f"Export file does not exist: {output_path}"
        }
        
    # Check PNG sequence directory
    if os.path.isdir(output_path):
        manifest_path = os.path.join(output_path, "manifest.json")
        if not os.path.exists(manifest_path):
            return {
                "verified": False,
                "error": "PNG sequence directory missing manifest.json"
            }
        png_files = [f for f in os.listdir(output_path) if f.endswith(".png")]
        if len(png_files) == 0:
            return {
                "verified": False,
                "error": "PNG sequence directory contains 0 images"
            }
            
        with open(manifest_path, "r") as mf:
            manifest_data = json.load(mf)
            
        return {
            "verified": True,
            "format": "PNG Sequence",
            "frame_count": len(png_files),
            "fps": manifest_data.get("fps"),
            "audio_reference": manifest_data.get("audio_reference"),
            "size_bytes": sum(os.path.getsize(os.path.join(output_path, f)) for f in os.listdir(output_path) if os.path.isfile(os.path.join(output_path, f)))
        }

    # Verify standard video file via FFprobe
    size_bytes = os.path.getsize(output_path)
    if size_bytes == 0:
        return {
            "verified": False,
            "error": "Export file is 0 bytes"
        }
        
    try:
        probe_info = probe_video(output_path)
    except Exception as e:
        return {
            "verified": False,
            "error": f"FFprobe failed to open exported file: {str(e)}"
        }
        
    width = probe_info["width"]
    height = probe_info["height"]
    duration = probe_info["duration"]
    fps = probe_info["fps"]
    has_audio = probe_info["has_audio"]
    codec = probe_info["codec_name"]
    
    # Check resolution match
    if expected_width and expected_height:
        if width != expected_width or height != expected_height:
            return {
                "verified": False,
                "error": f"Resolution mismatch: expected {expected_width}x{expected_height}, got {width}x{height}"
            }
            
    # Check duration plausibility
    if duration <= 0.0:
        return {
            "verified": False,
            "error": f"Export duration is non-plausible: {duration}s"
        }
    if expected_duration and abs(duration - expected_duration) > 2.0:
        return {
            "verified": False,
            "error": f"Duration discrepancy: expected ~{expected_duration}s, got {duration}s"
        }
        
    # Check audio requirement
    if require_audio and not has_audio:
        return {
            "verified": False,
            "error": "Audio was requested but no audio stream found in export"
        }
        
    # Check alpha channel verification for ProRes 4444
    has_alpha = False
    if require_alpha:
        # Check pix_fmt in ffprobe streams
        cmd = [
            "ffprobe", "-v", "quiet",
            "-print_format", "json",
            "-show_streams",
            output_path
        ]
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if res.returncode == 0:
            data = json.loads(res.stdout)
            for st in data.get("streams", []):
                pix_fmt = st.get("pix_fmt", "")
                if "yuva" in pix_fmt or "rgba" in pix_fmt or "ap4h" in st.get("codec_tag_string", ""):
                    has_alpha = True
                    break
        if not has_alpha:
            return {
                "verified": False,
                "error": "Transparency requested but output stream does not contain verified alpha channel"
            }
            
    size_formatted = f"{size_bytes / (1024 * 1024):.1f} MB" if size_bytes >= 1024 * 1024 else f"{size_bytes / 1024:.1f} KB"
    return {
        "verified": True,
        "format": codec,
        "width": width,
        "height": height,
        "fps": fps,
        "duration": duration,
        "has_audio": has_audio,
        "has_alpha": has_alpha,
        "size_bytes": size_bytes,
        "size_formatted": size_formatted
    }
