# Environment Report: ClearCut Local Baseline

**Generated:** 2026-07-18

## 1. System Specifications
- **Hardware Model:** MacBookAir10,1 (Apple M1, 8 Core CPU / 7-8 Core GPU)
- **Architecture:** `arm64` (Apple Silicon)
- **Total RAM:** 8.0 GB (8,589,934,592 bytes)
- **Available Storage:** ~19 GiB on `/System/Volumes/Data`

## 2. Environment Runtimes
- **Python:** Python 3.14.6 (System / Homebrew) / Python 3.11 available at `/opt/homebrew/bin/python3.11`
- **Node.js:** v26.3.1
- **FFmpeg:** 8.1.2 (built with Apple clang 21.0.0)

## 3. FFmpeg Encoders Available
- **H.264 / AVC:** `libx264`, `h264_videotoolbox` (Hardware Accelerated)
- **H.265 / HEVC:** `libx265`, `hevc_videotoolbox` (Hardware Accelerated)
- **Apple ProRes (Transparent Video):** `prores`, `prores_ks`, `prores_videotoolbox` (ProRes 4444 support confirmed)

## 4. PyTorch & Acceleration Baseline
- **PyTorch Version:** 2.10.0
- **Apple MPS (Metal Performance Shaders):** `True` (`torch.backends.mps.is_available()`)
- **MPS Tensor Allocation Test:** Verified (`tensor([1., 1., 1., 1., 1.], device='mps:0')`)
- **CUDA:** Not present / Not required (Apple Silicon native)

## 5. Viability Assessment for M1 8GB
- System is well-suited for streaming frame processing using lightweight Torch models (RVM / SAM 2.1 / ONNX) on MPS/CPU.
- 19 GiB available disk space allows local caching of model weights (~20MB - 300MB) and temporary frame processing buffers.
- VideoToolbox hardware acceleration enables ultra-fast FFmpeg encoding/decoding without thrashing CPU/RAM.
