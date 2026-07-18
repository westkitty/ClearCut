import os
import json
import subprocess
import shutil
import cv2
import numpy as np
from PIL import Image, ImageFilter

def probe_video(video_path: str) -> dict:
    """Uses ffprobe to extract comprehensive metadata from input video."""
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"Video file not found: {video_path}")
    
    cmd = [
        "ffprobe",
        "-v", "quiet",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        video_path
    ]
    
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"FFprobe failed for {video_path}: {res.stderr}")
    
    data = json.loads(res.stdout)
    video_stream = None
    audio_stream = None
    
    for stream in data.get("streams", []):
        if stream.get("codec_type") == "video" and video_stream is None:
            video_stream = stream
        elif stream.get("codec_type") == "audio" and audio_stream is None:
            audio_stream = stream
            
    if video_stream is None:
        raise ValueError("No video stream found in file")
        
    width = int(video_stream.get("width", 0))
    height = int(video_stream.get("height", 0))
    
    # Calculate FPS
    fps_raw = video_stream.get("r_frame_rate", "30/1")
    if "/" in fps_raw:
        num, den = fps_raw.split("/")
        fps = float(num) / float(den) if float(den) > 0 else 30.0
    else:
        fps = float(fps_raw)
        
    duration = float(data.get("format", {}).get("duration", 0.0))
    if duration == 0.0 and "duration" in video_stream:
        duration = float(video_stream.get("duration", 0.0))
        
    nb_frames = int(video_stream.get("nb_frames", 0))
    if nb_frames == 0 and duration > 0 and fps > 0:
        nb_frames = int(round(duration * fps))
        
    has_audio = audio_stream is not None
    audio_codec = audio_stream.get("codec_name") if has_audio else None
    
    return {
        "width": width,
        "height": height,
        "fps": round(fps, 2),
        "duration": round(duration, 2),
        "total_frames": nb_frames,
        "codec_name": video_stream.get("codec_name", "unknown"),
        "has_audio": has_audio,
        "audio_codec": audio_codec,
        "size_bytes": os.path.getsize(video_path)
    }

def extract_frames(video_path: str, output_dir: str, start_sec: float = None, duration_sec: float = None, target_fps: float = None) -> list:
    """Extracts video frames to a temporary directory as PNG images."""
    os.makedirs(output_dir, exist_ok=True)
    
    cmd = ["ffmpeg", "-y"]
    if start_sec is not None:
        cmd.extend(["-ss", str(start_sec)])
    if duration_sec is not None:
        cmd.extend(["-t", str(duration_sec)])
        
    cmd.extend(["-i", video_path])
    
    if target_fps is not None:
        cmd.extend(["-vf", f"fps={target_fps}"])
        
    cmd.append(os.path.join(output_dir, "frame_%05d.png"))
    
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg frame extraction failed: {res.stderr}")
        
    extracted = sorted([
        os.path.join(output_dir, f) for f in os.listdir(output_dir) if f.startswith("frame_") and f.endswith(".png")
    ])
    return extracted

def extract_audio_track(video_path: str, output_audio_path: str) -> bool:
    """Extracts audio stream from video file if present."""
    probe = probe_video(video_path)
    if not probe["has_audio"]:
        return False
        
    os.makedirs(os.path.dirname(output_audio_path), exist_ok=True)
    cmd = [
        "ffmpeg", "-y",
        "-i", video_path,
        "-vn", "-c:a", "copy",
        output_audio_path
    ]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        # Fallback to re-encode audio to AAC if stream copy fails
        cmd = [
            "ffmpeg", "-y",
            "-i", video_path,
            "-vn", "-c:a", "aac", "-b:a", "192k",
            output_audio_path
        ]
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if res.returncode != 0:
            return False
    return os.path.exists(output_audio_path) and os.path.getsize(output_audio_path) > 0

def mix_audio_tracks(source_audio_path: str, bg_audio_path: str, output_audio_path: str, bg_volume: float = 0.0) -> bool:
    """
    Blends/crossfades source audio stream with background video audio stream.
    bg_volume: float in [0.0, 1.0]
    """
    if not (os.path.exists(source_audio_path) and os.path.getsize(source_audio_path) > 0):
        if os.path.exists(bg_audio_path) and bg_volume > 0.0:
            shutil.copy(bg_audio_path, output_audio_path)
            return True
        return False
        
    if not (os.path.exists(bg_audio_path) and os.path.getsize(bg_audio_path) > 0) or bg_volume <= 0.0:
        shutil.copy(source_audio_path, output_audio_path)
        return True
        
    cmd = [
        "ffmpeg", "-y",
        "-i", source_audio_path,
        "-i", bg_audio_path,
        "-filter_complex", f"[0:a]volume=1.0[a1];[1:a]volume={bg_volume}[a2];[a1][a2]amix=inputs=2:duration=first[aout]",
        "-map", "[aout]",
        "-c:a", "aac", "-b:a", "192k",
        output_audio_path
    ]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode == 0 and os.path.exists(output_audio_path):
        return True
        
    shutil.copy(source_audio_path, output_audio_path)
    return True

def composite_frame(src_frame: np.ndarray, alpha_matte: np.ndarray, bg_config: dict, bg_frame: np.ndarray = None) -> np.ndarray:
    """
    Composites a single source RGB frame with an alpha matte according to background config.
    bg_config keys:
      - mode: 'transparent', 'color', 'image', 'blur', 'matte', 'video'
      - color: [R, G, B]
      - image_path: path to background image
      - blur_radius: integer blur radius for original background
    """
    h, w, c = src_frame.shape
    
    # Ensure alpha matte is float32 in [0, 1] with shape (h, w, 1)
    if alpha_matte.ndim == 2:
        alpha_3d = alpha_matte[..., None]
    else:
        alpha_3d = alpha_matte
    alpha_3d = np.clip(alpha_3d.astype(np.float32), 0.0, 1.0)
    
    mode = bg_config.get("mode", "color")
    
    if mode == "matte":
        matte_2d = (alpha_3d[..., 0] * 255.0).astype(np.uint8)
        return cv2.cvtColor(matte_2d, cv2.COLOR_GRAY2BGR)
        
    if mode == "transparent":
        src_bgr = src_frame
        src_rgb = cv2.cvtColor(src_bgr, cv2.COLOR_BGR2RGB)
        alpha_channel = (alpha_3d[..., 0] * 255.0).astype(np.uint8)
        rgba = np.dstack((src_rgb, alpha_channel))
        return rgba

    # Create background canvas [h, w, 3] in BGR
    if mode == "video" and bg_frame is not None:
        bg_bgr = cv2.resize(bg_frame, (w, h)).astype(np.float32)
    elif mode == "color":
        color_rgb = bg_config.get("color", [0, 255, 0])
        bg_bgr = np.full((h, w, 3), [color_rgb[2], color_rgb[1], color_rgb[0]], dtype=np.float32)
    elif mode == "blur":
        blur_ksize = bg_config.get("blur_radius", 21)
        if blur_ksize % 2 == 0:
            blur_ksize += 1
        bg_bgr = cv2.GaussianBlur(src_frame, (blur_ksize, blur_ksize), 0).astype(np.float32)
    elif mode == "image" and bg_config.get("image_path") and os.path.exists(bg_config["image_path"]):
        bg_img = cv2.imread(bg_config["image_path"])
        if bg_img is not None:
            bg_bgr = cv2.resize(bg_img, (w, h)).astype(np.float32)
        else:
            bg_bgr = np.zeros((h, w, 3), dtype=np.float32)
    else:
        bg_bgr = np.zeros((h, w, 3), dtype=np.float32)
        
    src_float = src_frame.astype(np.float32)
    comp_float = src_float * alpha_3d + bg_bgr * (1.0 - alpha_3d)
    return np.clip(comp_float, 0, 255).astype(np.uint8)

def encode_video_output(composited_frames_dir: str, output_path: str, fps: float, audio_path: str = None, export_type: str = "mp4", bitrate: str = "6000k") -> str:
    """
    Encodes composited frame directory into MP4, ProRes 4444 MOV, or PNG sequence.
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    frame_pattern = os.path.join(composited_frames_dir, "comp_%05d.png")
    
    if export_type == "png_seq":
        # PNG sequence: create directory output and write manifest
        target_seq_dir = output_path if os.path.isdir(output_path) else os.path.splitext(output_path)[0] + "_png_seq"
        os.makedirs(target_seq_dir, exist_ok=True)
        
        frames = sorted([os.path.join(composited_frames_dir, f) for f in os.listdir(composited_frames_dir) if f.startswith("comp_")])
        for idx, fpath in enumerate(frames):
            shutil.copy(fpath, os.path.join(target_seq_dir, f"frame_{idx:05d}.png"))
            
        manifest = {
            "fps": fps,
            "total_frames": len(frames),
            "audio_reference": audio_path if (audio_path and os.path.exists(audio_path)) else None,
            "format": "RGBA PNG Sequence"
        }
        with open(os.path.join(target_seq_dir, "manifest.json"), "w") as mf:
            json.dump(manifest, mf, indent=2)
            
        return target_seq_dir

    # Video output command
    cmd = [
        "ffmpeg", "-y",
        "-framerate", str(fps),
        "-i", frame_pattern
    ]
    
    if audio_path and os.path.exists(audio_path):
        cmd.extend(["-i", audio_path, "-c:a", "aac", "-b:a", "192k"])
        
    if export_type == "prores":
        # Verified Apple ProRes 4444 transparency stream
        cmd.extend([
            "-c:v", "prores_ks",
            "-profile:v", "4", # ProRes 4444 profile
            "-pix_fmt", "yuva444p10le"
        ])
    else:
        # Standard H.264 MP4
        cmd.extend([
            "-c:v", "h264_videotoolbox",
            "-b:v", bitrate,
            "-pix_fmt", "yuv420p"
        ])
        
    cmd.extend([
        "-metadata", "title=ClearCut Local Export",
        "-metadata", "encoder=ClearCut Local 1.0"
    ])
    cmd.append(output_path)
    
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        # Fallback to libx264 if hardware encoder fails
        if export_type != "prores":
            cmd_fallback = [
                "ffmpeg", "-y",
                "-framerate", str(fps),
                "-i", frame_pattern
            ]
            if audio_path and os.path.exists(audio_path):
                cmd_fallback.extend(["-i", audio_path, "-c:a", "aac"])
            cmd_fallback.extend([
                "-c:v", "libx264",
                "-preset", "fast",
                "-pix_fmt", "yuv420p",
                output_path
            ])
            res_fb = subprocess.run(cmd_fallback, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            raise RuntimeError(f"FFmpeg ProRes encoding failed: {res.stderr}")
            
    return output_path

def package_png_sequence_zip(frames_dir: str, output_zip_path: str, fps: float, width: int, height: int) -> str:
    """
    Packages RGBA PNG frames from frames_dir into a single .zip file with manifest.json.
    """
    import zipfile
    
    os.makedirs(os.path.dirname(output_zip_path), exist_ok=True)
    frame_files = sorted([f for f in os.listdir(frames_dir) if f.endswith(".png")])
    
    manifest = {
        "app": "ClearCut Local",
        "format": "RGBA PNG Sequence",
        "total_frames": len(frame_files),
        "fps": fps,
        "width": width,
        "height": height,
        "has_alpha": True
    }
    
    with zipfile.ZipFile(output_zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        zipf.writestr("manifest.json", json.dumps(manifest, indent=2))
        for fname in frame_files:
            fpath = os.path.join(frames_dir, fname)
            zipf.write(fpath, arcname=f"frames/{fname}")
            
    return output_zip_path

