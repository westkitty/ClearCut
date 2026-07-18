# Final Validation Report: ClearCut Local

**Execution Date:** 2026-07-18
**Target System:** macOS Apple Silicon M1 (MacBookAir10,1 - 8GB RAM)

## Verification Protocol Checklist & Results

| Check Step | Validation Action | Command / Method | Expected Result | Actual Result | Pass/Fail |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Environment Gate** | Probe System Specs | `sysctl`, `df`, `ffmpeg` | Apple Silicon M1, 8GB RAM, VideoToolbox encoders | M1 Air 8GB, VideoToolbox H264 & ProRes | **PASS** |
| **2. Model Spike** | 10-Frame MPS Inference | `./model_test.sh` | MPS device execution, continuous soft alpha mattes, low RAM | 22.01 MB MPS memory, 10 soft alpha PNGs written | **PASS** |
| **3. Unit Tests** | PyTest Backend Suite | `./test.sh` | All unit tests pass | `4 passed in 1.66s` | **PASS** |
| **4. Smoke Test** | E2E Real Inference & Exports | `./smoke_test.sh` | Real video composite, ProRes 4444 MOV with alpha, matte video, audio muxing | All 3 exports created and verified with FFprobe | **PASS** |
| **5. Frontend Build** | Production Vite Bundle | `npm run build` | Zero TypeScript errors, static production bundle | `built in 1.02s` (`dist/` generated) | **PASS** |
| **6. Verification Contract**| FFprobe Alpha Channel Check | `backend/verifier.py` | `has_alpha: True` on ProRes 4444 MOV export | Confirmed `has_alpha: True` | **PASS** |
