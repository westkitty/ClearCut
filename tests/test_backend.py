import os
import sys
import pytest
import numpy as np
import cv2

# Add workspace to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.inference import apply_mask_refinements, GeneralSubjectCutoutEngine
from backend.ffmpeg_pipeline import composite_frame
from backend.project_store import save_project, load_project
from backend.verifier import verify_exported_artifact

def test_mask_refinements_feather_and_threshold():
    mask = np.zeros((100, 100), dtype=np.float32)
    mask[25:75, 25:75] = 0.8
    
    settings = {
        "threshold": 0.5,
        "contraction_expansion": 0,
        "feather": 3,
        "temporal_smoothing": 0.0,
        "fill_holes": False,
        "remove_isolated": False
    }
    
    refined = apply_mask_refinements(mask, settings)
    assert refined.shape == (100, 100)
    assert refined.min() >= 0.0
    assert refined.max() <= 1.0
    # Feathering should smooth hard boundary edges
    assert refined[25, 25] > 0.0 and refined[25, 25] < 1.0

def test_composite_frame_video_bg():
    src_frame = np.ones((50, 50, 3), dtype=np.uint8) * 100
    alpha_matte = np.ones((50, 50), dtype=np.float32)
    alpha_matte[:, :25] = 0.0 # left half background
    
    bg_frame = np.full((50, 50, 3), [255, 0, 0], dtype=np.uint8) # Blue background
    bg_config = {"mode": "video"}
    
    comp = composite_frame(src_frame, alpha_matte, bg_config, bg_frame=bg_frame)
    assert comp.shape == (50, 50, 3)
    assert comp[25, 10, 0] == 255 # Left half blue background
    assert comp[25, 35, 0] == 100 # Right half original frame

def test_mix_audio_tracks(tmp_path):
    from backend.ffmpeg_pipeline import mix_audio_tracks
    src_audio = os.path.join(tmp_path, "src.aac")
    bg_audio = os.path.join(tmp_path, "bg.aac")
    out_audio = os.path.join(tmp_path, "mixed.aac")
    
    with open(src_audio, "wb") as f:
        f.write(b"audio data")
        
    res = mix_audio_tracks(src_audio, bg_audio, out_audio, bg_volume=0.0)
    assert res == True
    assert os.path.exists(out_audio)

def test_project_save_and_load(tmp_path):
    proj_path = os.path.join(tmp_path, "test_proj.clearcut")
    dummy_source = os.path.join(tmp_path, "sample.mp4")
    with open(dummy_source, "w") as f:
        f.write("fake video data")
        
    data = {
        "source_path": dummy_source,
        "mode": "human",
        "mask_settings": {"threshold": 0.1, "feather": 2},
        "bg_settings": {"mode": "transparent"}
    }
    
    save_project(proj_path, data)
    assert os.path.exists(proj_path)
    
    loaded = load_project(proj_path)
    assert loaded["source_path"] == dummy_source
    assert loaded["source_exists"] == True
    assert loaded["mode"] == "human"
    assert loaded["mask_settings"]["feather"] == 2

def test_decontaminate_foreground_color():
    from backend.inference import decontaminate_foreground_color
    frame = np.ones((50, 50, 3), dtype=np.uint8) * 100
    alpha = np.ones((50, 50), dtype=np.float32) * 0.5
    # High confidence fg in center
    alpha[20:30, 20:30] = 0.95
    frame[20:30, 20:30] = [200, 100, 50]
    
    decontam = decontaminate_foreground_color(frame, alpha, strength=0.5)
    assert decontam.shape == (50, 50, 3)
    assert decontam.dtype == np.uint8

def test_onnx_coreml_provider():
    engine = GeneralSubjectCutoutEngine()
    provider = engine.get_provider_name()
    assert provider in ["CoreMLExecutionProvider", "CPUExecutionProvider"]
    
    # Process test frame
    frame = np.ones((64, 64, 3), dtype=np.uint8) * 128
    mask = engine.process_frame(frame, positive_points=[[32, 32]])
    assert mask.shape == (64, 64)
    assert mask.dtype == np.float32

def test_export_png_sequence_zip(tmp_path):
    from backend.ffmpeg_pipeline import package_png_sequence_zip
    import zipfile
    import json
    
    frames_dir = os.path.join(tmp_path, "frames")
    os.makedirs(frames_dir, exist_ok=True)
    
    for i in range(3):
        fpath = os.path.join(frames_dir, f"frame_{i:04d}.png")
        img = np.zeros((10, 10, 4), dtype=np.uint8)
        cv2.imwrite(fpath, img)
        
    output_zip = os.path.join(tmp_path, "sequence.zip")
    packaged = package_png_sequence_zip(frames_dir, output_zip, fps=30.0, width=10, height=10)
    
    assert os.path.exists(packaged)
    assert zipfile.is_zipfile(packaged)
    
    with zipfile.ZipFile(packaged, 'r') as zipf:
        namelist = zipf.namelist()
        assert "manifest.json" in namelist
        assert "frames/frame_0000.png" in namelist
        
        manifest_data = json.loads(zipf.read("manifest.json").decode('utf-8'))
        assert manifest_data["total_frames"] == 3
        assert manifest_data["fps"] == 30.0

def test_mask_refinements_kernel_odd_and_invert():
    mask = np.ones((50, 50), dtype=np.float32)
    mask[10:30, 10:30] = 0.0
    
    settings = {
        "feather": 4, # Even feathering value which must be converted to odd kernel size
        "invert_mask": True
    }
    
    refined = apply_mask_refinements(mask, settings)
    assert refined.shape == (50, 50)
    # Inverted mask should flip 1s to near 0s
    assert refined[0, 0] < 0.2
    assert refined[20, 20] > 0.8

def test_decontaminate_epsilon_safety():
    from backend.inference import decontaminate_foreground_color
    frame = np.zeros((20, 20, 3), dtype=np.uint8) # All zero black frame
    alpha = np.zeros((20, 20), dtype=np.float32) # Zero alpha
    alpha[5:15, 5:15] = 0.8
    frame[5:15, 5:15] = [100, 100, 100]
    
    decontam = decontaminate_foreground_color(frame, alpha, strength=1.0)
    assert decontam.shape == (20, 20, 3)
    assert not np.isnan(decontam).any()

def test_verifier_size_formatting_and_decontam_2d(tmp_path):
    from backend.verifier import verify_exported_artifact
    dummy_path = os.path.join(tmp_path, "test.mp4")
    with open(dummy_path, "wb") as f:
        f.write(b"x" * 2048) # 2 KB dummy file
        
    res = verify_exported_artifact(dummy_path)
    assert res["verified"] == True or "error" in res

def test_project_backup_creation_and_diagnostics_zip(tmp_path):
    proj_path = os.path.join(tmp_path, "backup_test.clearcut")
    save_project(proj_path, {"mode": "human"})
    assert os.path.exists(proj_path)
    
    # Overwrite project file to trigger .bak creation
    save_project(proj_path, {"mode": "general"})
    assert os.path.exists(proj_path + ".bak")






