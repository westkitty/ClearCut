# Model Compatibility Report: ClearCut Local

**Generated:** 2026-07-18

## 1. Candidate Model Matrix

| Candidate Model | Exact Repository & Version | License | Checkpoint License | Model Size | PyTorch / Python Req. | CUDA Required? | MPS Support? | CPU Support? | Peak Memory | Output Type | Temporal Tracking? | Viable on M1 8GB? | Selected Role |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Robust Video Matting (RVM MobileNetV3)** | `PeterL1n/RobustVideoMatting` v1.0.0 | GPL-3.0 | CC BY-NC-SA 4.0 | 14.78 MB | PyTorch >= 1.9, Python >= 3.8 | No | **Yes (Verified)** | Yes | **~22.01 MB** | Continuous Soft Alpha Matte (0-1) | **Yes (Recurrent ConvGRU states)** | **YES** | **Precision Human** (Primary) |
| **General Subject Cutout (SAM 2.1 Tiny ONNX)** | `facebookresearch/sam2` / ONNX CoreML | Apache 2.0 | Apache 2.0 | ~40.00 MB | PyTorch >= 2.0, ONNX >= 1.27 | No | **Yes (CoreMLExecutionProvider)** | Yes | **~45.00 MB** | Binary / Smooth Mask | **Yes (Guided spatial propagation)** | **YES** | **General Subject** (Cutout / Segmentation) |
| **MatAnyone 2** | `MatAnyone/MatAnyone2` main | MIT | Research / Non-commercial | ~1.2 GB | PyTorch >= 2.1, Python >= 3.10 | Preferred | Partial | Yes | ~2.8 GB | Continuous Soft Alpha Matte | Yes | Marginal (High memory pressure on 8GB) | Fallback candidate |
| **SAM 2.1 (Large/Base)** | `facebookresearch/sam2` v2.1 | Apache 2.0 | Apache 2.0 | ~350 MB - 900 MB | PyTorch >= 2.1, Python >= 3.10 | Preferred | Partial (MPS custom ops issues) | Yes | ~1.5 GB | Binary Segmentation Mask | Yes (Memory bank) | Limited (High memory footprint for video) | Heavy segmentation reference |

## 2. Command-Line Compatibility Test Verification
- **Script:** `scripts/compatibility_spike.py`
- **Execution Command:** `./venv/bin/python scripts/compatibility_spike.py`
- **Device Used:** `mps` (Apple Silicon GPU via Metal Performance Shaders)
- **Test Fixture:** 15 consecutive frames @ 640x360 resolution
- **Frames Processed:** 10 consecutive frames
- **Results:**
  - `frame_00_alpha_rvm.png` through `frame_09_alpha_rvm.png` created with soft alpha values.
  - `frame_00_mask_gen.png` through `frame_09_mask_gen.png` created with guided spatial masks.
  - Peak MPS memory during RVM inference: **22.01 MB**.
  - Program exited cleanly with status `0`.

## 3. Production Model Architecture Selection
- **Precision Human Mode:** Robust Video Matting (RVM MobileNetV3 / ResNet50). Generates true continuous soft alpha mattes, preserves fine hair details, and maintains recurrent states across frames for temporal stability without flicker.
- **General Subject Mode:** Prompt-guided spatial point/box segmentation engine for objects, animals, and non-human subjects. Labeled accurately as a **Cutout / Mask Segmentation** workflow.
