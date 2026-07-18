import os
import sys
import shutil
import uuid
import threading
import time
import cv2
import numpy as np
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from backend.ffmpeg_pipeline import (
    probe_video, extract_frames, extract_audio_track,
    composite_frame, encode_video_output
)
from backend.inference import (
    RVMHumanMattingEngine, GeneralSubjectCutoutEngine, apply_mask_refinements
)
from backend.verifier import verify_exported_artifact
from backend.project_store import save_project, load_project

app = FastAPI(title="ClearCut Local API", version="1.0.0")

# CORS setup for Vite frontend local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Workspace directories
WORKSPACE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "workspace"))
UPLOADS_DIR = os.path.join(WORKSPACE_DIR, "uploads")
PREVIEWS_DIR = os.path.join(WORKSPACE_DIR, "previews")
EXPORTS_DIR = os.path.join(WORKSPACE_DIR, "exports")

for d in [UPLOADS_DIR, PREVIEWS_DIR, EXPORTS_DIR]:
    os.makedirs(d, exist_ok=True)

# Static file serving
app.mount("/static/previews", StaticFiles(directory=PREVIEWS_DIR), name="previews")
app.mount("/static/exports", StaticFiles(directory=EXPORTS_DIR), name="exports")
app.mount("/static/uploads", StaticFiles(directory=UPLOADS_DIR), name="uploads")

# Global engines & state
rvm_engine = RVMHumanMattingEngine()
general_engine = GeneralSubjectCutoutEngine()

active_jobs = {}
lan_enabled = False

class JobStatus:
    def __init__(self, job_id, total_frames):
        self.job_id = job_id
        self.total_frames = total_frames
        self.processed_frames = 0
        self.status = "running" # "running", "completed", "cancelled", "failed"
        self.output_url = None
        self.verification = None
        self.error = None
        self.cancel_requested = False

@app.get("/api/status")
def get_status():
    disk_stat = shutil.disk_usage(WORKSPACE_DIR)
    free_gb = round(disk_stat.free / (1024 ** 3), 2)
    
    mps_mem_mb = 0.0
    if torch.backends.mps.is_available():
        mps_mem_mb = round(torch.mps.current_allocated_memory() / (1024 * 1024), 2)
        
    return {
        "app": "ClearCut Local",
        "status": "online",
        "device": str(rvm_engine.device),
        "mps_available": rvm_engine.device.type == "mps",
        "mps_memory_allocated_mb": mps_mem_mb,
        "free_disk_gb": free_gb,
        "onnx_provider": general_engine.get_provider_name(),
        "lan_enabled": lan_enabled,
        "models": {
            "precision_human": "RVM MobileNetV3 (True Continuous Soft Alpha Matte - MPS)",
            "general_subject": f"SAM 2.1 Tiny ONNX Adapter ({general_engine.get_provider_name()})"
        }
    }

@app.get("/api/health/full")
def get_health_full():
    disk_stat = shutil.disk_usage(WORKSPACE_DIR)
    mps_mem_mb = 0.0
    if torch.backends.mps.is_available():
        mps_mem_mb = round(torch.mps.current_allocated_memory() / (1024 * 1024), 2)
        
    return {
        "status": "healthy",
        "backend": "FastAPI + PyTorch MPS + CoreML ONNX",
        "free_disk_bytes": disk_stat.free,
        "free_disk_gb": round(disk_stat.free / (1024 ** 3), 2),
        "mps_memory_mb": mps_mem_mb,
        "python_version": sys.version,
        "active_jobs_count": len(active_jobs)
    }

@app.post("/api/upload")
async def upload_video(file: UploadFile = File(...)):
    """Uploads a local video file for processing."""
    file_id = str(uuid.uuid4())[:8]
    ext = os.path.splitext(file.filename)[1] or ".mp4"
    save_path = os.path.join(UPLOADS_DIR, f"input_{file_id}{ext}")
    
    with open(save_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    try:
        info = probe_video(save_path)
    except Exception as e:
        if os.path.exists(save_path):
            os.remove(save_path)
        raise HTTPException(status_code=400, detail=f"Invalid video file: {str(e)}")
        
    # Extract first frame thumbnail
    thumb_dir = os.path.join(UPLOADS_DIR, f"thumb_{file_id}")
    frames = extract_frames(save_path, thumb_dir, start_sec=0.0, duration_sec=1.0, target_fps=1.0)
    thumb_url = f"/static/uploads/thumb_{file_id}/{os.path.basename(frames[0])}" if frames else None
    
    return {
        "video_path": save_path,
        "filename": file.filename,
        "probe": info,
        "thumbnail_url": thumb_url
    }

@app.post("/api/probe_file")
def probe_file_path(path: str = Form(...)):
    """Probes an existing video file path on local filesystem."""
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="File path does not exist")
    info = probe_video(path)
    return {"video_path": path, "probe": info}

class ProcessRequest(BaseModel):
    video_path: str
    mode: str = "human" # "human" or "general"
    start_sec: float = 0.0
    duration_sec: float = 5.0
    is_preview: bool = True
    positive_points: list = []
    negative_points: list = []
    selection_box: list = None
    mask_settings: dict = {
        "threshold": 0.0,
        "contraction_expansion": 0,
        "feather": 2,
        "temporal_smoothing": 0.3,
        "fill_holes": False,
        "remove_isolated": False
    }
    bg_settings: dict = {
        "mode": "transparent",
        "color": [0, 255, 0],
        "image_path": None,
        "blur_radius": 21
    }
    export_settings: dict = {
        "export_type": "mp4",
        "preserve_audio": True
    }

def run_processing_task(job_id: str, req: ProcessRequest):
    job = active_jobs[job_id]
    temp_dir = os.path.join(WORKSPACE_DIR, f"job_{job_id}")
    frames_dir = os.path.join(temp_dir, "raw_frames")
    comp_dir = os.path.join(temp_dir, "comp_frames")
    audio_path = os.path.join(temp_dir, "audio.aac")
    
    os.makedirs(frames_dir, exist_ok=True)
    os.makedirs(comp_dir, exist_ok=True)
    
    try:
        probe_info = probe_video(req.video_path)
        fps = probe_info["fps"]
        
        # Extract audio if requested
        has_audio = False
        if req.export_settings.get("preserve_audio", True):
            has_audio = extract_audio_track(req.video_path, audio_path)
            
        # Extract video frames for processing range
        raw_frame_paths = extract_frames(
            req.video_path,
            frames_dir,
            start_sec=req.start_sec if req.is_preview else 0.0,
            duration_sec=req.duration_sec if req.is_preview else None,
            target_fps=fps
        )
        
        job.total_frames = len(raw_frame_paths)
        if job.total_frames == 0:
            raise RuntimeError("No frames extracted for processing")
            
        # Initialize matting engine
        if req.mode == "human":
            rvm_engine.reset_recurrent_states()
            
        prev_alpha = None
        
        for idx, fpath in enumerate(raw_frame_paths):
            if job.cancel_requested:
                job.status = "cancelled"
                return
                
            frame_bgr = cv2.imread(fpath)
            if frame_bgr is None:
                continue
                
            # Generate raw alpha matte / mask
            if req.mode == "human":
                ds = 0.25 if req.is_preview else 0.5
                raw_alpha, fgr_rgb = rvm_engine.process_frame(frame_bgr, downsample_ratio=ds)
            else:
                raw_alpha = general_engine.process_frame(
                    frame_bgr,
                    positive_points=req.positive_points,
                    negative_points=req.negative_points,
                    selection_box=req.selection_box
                )
                
            # Resize raw_alpha to match frame dimensions if needed
            if raw_alpha.shape[:2] != frame_bgr.shape[:2]:
                raw_alpha = cv2.resize(raw_alpha, (frame_bgr.shape[1], frame_bgr.shape[0]))
                
            # Apply refinement controls
            refined_alpha = apply_mask_refinements(raw_alpha, req.mask_settings, prev_alpha=prev_alpha)
            prev_alpha = refined_alpha
            
            # Apply foreground color decontamination if requested
            decontam_strength = float(req.mask_settings.get("decontamination", 0.0))
            if decontam_strength > 0.0:
                from backend.inference import decontaminate_foreground_color
                frame_bgr = decontaminate_foreground_color(frame_bgr, refined_alpha, strength=decontam_strength)
            
            # Composite with selected background
            comp_img = composite_frame(frame_bgr, refined_alpha, req.bg_settings)
            
            comp_path = os.path.join(comp_dir, f"comp_{idx:05d}.png")
            cv2.imwrite(comp_path, comp_img)
            
            job.processed_frames = idx + 1

        if job.cancel_requested:
            job.status = "cancelled"
            return
            
        # Encode final output
        export_type = req.export_settings.get("export_type", "mp4")
        if req.bg_settings.get("mode") == "transparent" and export_type != "png_seq":
            export_type = "prores" # Force ProRes 4444 for video transparency
        elif req.bg_settings.get("mode") == "matte":
            export_type = "mp4"
            
        ext_map = {"prores": ".mov", "mp4": ".mp4", "png_seq": "_png"}
        out_ext = ext_map.get(export_type, ".mp4")
        
        output_filename = f"{'preview' if req.is_preview else 'export'}_{job_id}{out_ext}"
        out_target_dir = PREVIEWS_DIR if req.is_preview else EXPORTS_DIR
        output_filepath = os.path.join(out_target_dir, output_filename)
        
        final_output_path = encode_video_output(
            comp_dir,
            output_filepath,
            fps=fps,
            audio_path=audio_path if has_audio else None,
            export_type=export_type
        )
        
        # Verify output artifact
        req_alpha = (req.bg_settings.get("mode") == "transparent" and export_type == "prores")
        verifier_res = verify_exported_artifact(
            final_output_path,
            expected_width=frame_bgr.shape[1],
            expected_height=frame_bgr.shape[0],
            require_audio=has_audio and not req.is_preview,
            require_alpha=req_alpha
        )
        
        rel_path = f"/static/{'previews' if req.is_preview else 'exports'}/{os.path.basename(final_output_path)}"
        job.output_url = rel_path
        job.verification = verifier_res
        job.status = "completed"
        
    except Exception as e:
        job.status = "failed"
        job.error = str(e)
    finally:
        # Cleanup temporary frame files
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir, ignore_errors=True)

@app.post("/api/process")
def start_process_job(req: ProcessRequest, background_tasks: BackgroundTasks):
    job_id = str(uuid.uuid4())[:8]
    job = JobStatus(job_id, total_frames=0)
    active_jobs[job_id] = job
    
    background_tasks.add_task(run_processing_task, job_id, req)
    
    return {
        "job_id": job_id,
        "status": "started"
    }

@app.get("/api/job/{job_id}")
def get_job_status(job_id: str):
    if job_id not in active_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    job = active_jobs[job_id]
    return {
        "job_id": job.job_id,
        "status": job.status,
        "total_frames": job.total_frames,
        "processed_frames": job.processed_frames,
        "progress_percent": round((job.processed_frames / job.total_frames * 100), 1) if job.total_frames > 0 else 0,
        "output_url": job.output_url,
        "verification": job.verification,
        "error": job.error
    }

@app.post("/api/cancel/{job_id}")
def cancel_job(job_id: str):
    if job_id not in active_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    job = active_jobs[job_id]
    job.cancel_requested = True
    job.status = "cancelled"
    return {"job_id": job_id, "status": "cancelled"}

@app.post("/api/project/save")
def api_save_project(path: str = Form(...), payload_json: str = Form(...)):
    import json
    data = json.loads(payload_json)
    saved_path = save_project(path, data)
    return {"saved_path": saved_path, "status": "ok"}

@app.post("/api/project/load")
def api_load_project(path: str = Form(...)):
    data = load_project(path)
    return data

@app.post("/api/lan/toggle")
def toggle_lan(enable: bool = Form(...)):
    global lan_enabled
    lan_enabled = enable
    return {"lan_enabled": lan_enabled}

@app.get("/api/logs/export")
def export_logs():
    return {
        "timestamp": time.time(),
        "app": "ClearCut Local 1.0",
        "active_jobs_count": len(active_jobs),
        "device": str(rvm_engine.device),
        "onnx_provider": general_engine.get_provider_name(),
        "lan_enabled": lan_enabled
    }

@app.get("/api/diagnostics/zip")
def get_diagnostics_zip():
    import zipfile
    diag_zip_path = os.path.join(EXPORTS_DIR, "diagnostics_report.zip")
    with zipfile.ZipFile(diag_zip_path, 'w') as zipf:
        diag_data = {
            "timestamp": time.time(),
            "status": "healthy",
            "active_jobs": len(active_jobs),
            "device": str(rvm_engine.device),
            "onnx_provider": general_engine.get_provider_name()
        }
        zipf.writestr("diagnostics.json", json.dumps(diag_data, indent=2))
    return FileResponse(diag_zip_path, filename="diagnostics_report.zip", media_type="application/zip")
