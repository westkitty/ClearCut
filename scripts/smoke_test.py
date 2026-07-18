import os
import sys
import time
import math
import numpy as np
import cv2
import subprocess

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.ffmpeg_pipeline import (
    probe_video, composite_frame, encode_video_output, extract_audio_track
)
from backend.inference import RVMHumanMattingEngine, apply_mask_refinements
from backend.verifier import verify_exported_artifact

def create_synthetic_fixture_video(output_path: str, num_frames=30, width=640, height=360, fps=30):
    """Creates a 1-second synthetic video fixture with moving subject and synthetic audio stream."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    temp_frames_dir = os.path.join(os.path.dirname(output_path), "fixture_raw_frames")
    os.makedirs(temp_frames_dir, exist_ok=True)
    
    for i in range(num_frames):
        bg = np.zeros((height, width, 3), dtype=np.uint8)
        # Background gradient pattern
        for y in range(0, height, 10):
            bg[y:y+10, :] = [(x % 255, (y + i * 4) % 255, 128) for x in range(width)]
            
        # Moving foreground subject (person shape - circle head + ellipse body)
        cx = int(width / 2 + math.sin(i * 0.2) * 80)
        cy = int(height / 2 + math.cos(i * 0.2) * 30)
        
        # Draw head
        cv2.circle(bg, (cx, cy - 40), 35, (220, 180, 140), -1)
        # Draw body
        cv2.ellipse(bg, (cx, cy + 50), (60, 80), 0, 0, 360, (50, 100, 200), -1)
        
        frame_path = os.path.join(temp_frames_dir, f"frame_{i:05d}.png")
        cv2.imwrite(frame_path, bg)
        
    # Generate synthetic audio tone
    audio_wav = os.path.join(os.path.dirname(output_path), "fixture_audio.wav")
    cmd_audio = [
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", "sine=frequency=440:duration=1",
        audio_wav
    ]
    subprocess.run(cmd_audio, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    
    # Combine frames + audio into synthetic video
    cmd_mux = [
        "ffmpeg", "-y",
        "-framerate", str(fps),
        "-i", os.path.join(temp_frames_dir, "frame_%05d.png"),
        "-i", audio_wav,
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        output_path
    ]
    res = subprocess.run(cmd_mux, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Failed to create fixture video: {res.stderr}")
        
    return output_path

def main():
    print("=== ClearCut Local End-To-End Smoke Test ===")
    smoke_dir = os.path.abspath(os.path.join("outputs", "smoke_test"))
    os.makedirs(smoke_dir, exist_ok=True)
    
    fixture_video = os.path.join(smoke_dir, "input_fixture.mp4")
    print(f"Step 1: Generating 1-second synthetic video fixture ({fixture_video})...")
    create_synthetic_fixture_video(fixture_video, num_frames=30, width=640, height=360, fps=30)
    
    probe = probe_video(fixture_video)
    print(f"Fixture probe: {probe['width']}x{probe['height']} @ {probe['fps']} fps, duration: {probe['duration']}s, audio: {probe['has_audio']}")
    assert probe['width'] == 640 and probe['height'] == 360
    assert probe['has_audio'] == True
    
    print("\nStep 2: Running Real RVM Inference Engine on Apple Silicon MPS...")
    engine = RVMHumanMattingEngine()
    engine.ensure_model_loaded()
    print(f"Loaded engine device: {engine.device}")
    
    comp_frames_dir = os.path.join(smoke_dir, "comp_frames")
    matte_frames_dir = os.path.join(smoke_dir, "matte_frames")
    os.makedirs(comp_frames_dir, exist_ok=True)
    os.makedirs(matte_frames_dir, exist_ok=True)
    
    cap = cv2.VideoCapture(fixture_video)
    frame_idx = 0
    prev_alpha = None
    
    t0 = time.time()
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
            
        raw_alpha, fgr = engine.process_frame(frame, downsample_ratio=0.25)
        refined_alpha = apply_mask_refinements(
            raw_alpha,
            settings={"feather": 2, "temporal_smoothing": 0.3},
            prev_alpha=prev_alpha
        )
        prev_alpha = refined_alpha
        
        # Composite 1: Green solid background
        comp_img = composite_frame(frame, refined_alpha, {"mode": "color", "color": [0, 255, 0]})
        cv2.imwrite(os.path.join(comp_frames_dir, f"comp_{frame_idx:05d}.png"), comp_img)
        
        # Composite 2: Grayscale matte
        matte_img = composite_frame(frame, refined_alpha, {"mode": "matte"})
        cv2.imwrite(os.path.join(matte_frames_dir, f"comp_{frame_idx:05d}.png"), matte_img)
        
        frame_idx += 1
        
    cap.release()
    t1 = time.time()
    print(f"Processed {frame_idx} frames in {t1 - t0:.2f}s ({(frame_idx / (t1 - t0)):.2f} FPS)")
    
    # Extract audio
    audio_path = os.path.join(smoke_dir, "extracted_audio.aac")
    has_audio = extract_audio_track(fixture_video, audio_path)
    print(f"Audio track extracted: {has_audio}")
    
    print("\nStep 3: Encoding Composite Video (MP4)...")
    mp4_export = os.path.join(smoke_dir, "export_composite.mp4")
    encode_video_output(comp_frames_dir, mp4_export, fps=30.0, audio_path=audio_path if has_audio else None, export_type="mp4")
    ver_mp4 = verify_exported_artifact(mp4_export, expected_width=640, expected_height=360, require_audio=True)
    print("MP4 Verification Result:", ver_mp4)
    assert ver_mp4["verified"] == True
    
    print("\nStep 4: Encoding Transparent Video (ProRes 4444 MOV)...")
    mov_export = os.path.join(smoke_dir, "export_transparent.mov")
    encode_video_output(comp_frames_dir, mov_export, fps=30.0, audio_path=audio_path if has_audio else None, export_type="prores")
    ver_mov = verify_exported_artifact(mov_export, expected_width=640, expected_height=360, require_alpha=True)
    print("ProRes 4444 Verification Result:", ver_mov)
    assert ver_mov["verified"] == True
    assert ver_mov["has_alpha"] == True
    
    print("\nStep 5: Encoding Grayscale Matte Video...")
    matte_export = os.path.join(smoke_dir, "export_matte.mp4")
    encode_video_output(matte_frames_dir, matte_export, fps=30.0, audio_path=None, export_type="mp4")
    ver_matte = verify_exported_artifact(matte_export, expected_width=640, expected_height=360)
    print("Matte Verification Result:", ver_matte)
    assert ver_matte["verified"] == True
    
    print("\n>>> ALL SMOKE TEST CHECKS PASSED SUCCESSFULLY! <<<")
    return 0

if __name__ == "__main__":
    sys.exit(main())
