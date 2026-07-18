# Architecture: ClearCut Local

## System Architecture Overview

```
 ┌────────────────────────────────────────────────────────┐
 │            React + TypeScript + Vite Frontend          │
 │  - TopBar (Localhost Badge, Model Status, LAN Toggle)   │
 │  - SourcePanel (Metadata, Mode Switcher, Point Prompts) │
 │  - Viewer (View Modes, Canvas Overlays, Zoom/Pan)      │
 │  - RefinementPanel (Mask Sliders, Background Select)   │
 │  - TimelineBar (Scrubber, In/Out Points, Cancel)       │
 └───────────────────────────┬────────────────────────────┘
                             │ REST / Static Files
 ┌───────────────────────────▼────────────────────────────┐
 │               FastAPI Local Server (Port 8000)         │
 │  - app.py (Endpoints, Uploads, Bounded Jobs, Cancellation)│
 └─────────────┬──────────────────────────┬───────────────┘
               │                          │
 ┌─────────────▼─────────────┐ ┌──────────▼───────────────┐
 │   PyTorch MPS Inference   │ │    FFmpeg Pipeline     │
 │ - RVM Precision Human     │ │ - Metadata Probing     │
 │ - General Subject Cutout  │ │ - Frame Extraction     │
 │ - Recurrent State Memory  │ │ - Background Compositing│
 │ - Refinement Post-Proc    │ │ - ProRes 4444 / H.264  │
 └───────────────────────────┘ └──────────┬───────────────┘
                                          │
                               ┌──────────▼───────────────┐
                               │  FFprobe Verifier Module │
                               │  - Size, Duration Check  │
                               │  - Audio Stream Check    │
                               │  - Verified Alpha Stream │
                               └──────────────────────────┘
```

## Data Flow & Streaming Processing
1. **Video Import:** The user imports a video file. FFprobe extracts stream metadata (dimensions, fps, duration, audio streams).
2. **Subject Prompts & Preview:** In/Out preview points select a ~5 second proxy range.
3. **Inference & State Recurrence:**
   - **Precision Human Mode:** Robust Video Matting (RVM MobileNetV3) model runs on Apple Silicon Metal Performance Shaders (`mps`). Recurrent ConvGRU tensor states (`r1, r2, r3, r4`) are maintained sequentially frame-to-frame to eliminate temporal flicker.
   - **General Subject Mode:** Spatial point/box region prompts guide object cutout segmentation.
4. **Mask Refinement Engine:** Raw alpha mattes undergo post-processing: cutoff thresholding, morph erosion/dilation, Gaussian edge feathering, and exponential moving average temporal smoothing.
5. **Compositing & Video Encoding:** Frames are blended with chosen background (transparent, color, blur, or matte) and encoded via FFmpeg VideoToolbox hardware acceleration (`h264_videotoolbox` / `prores_ks`).
6. **FFprobe Verification:** Artifacts are probed immediately after export to verify duration, resolution, audio presence, and alpha channel validity.
