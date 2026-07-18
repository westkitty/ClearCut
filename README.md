# ClearCut Local

**ClearCut Local** is a real local-first desktop application for removing and replacing video backgrounds with continuous soft alpha matting, temporal stability, interactive subject selection, live preview refinement, transparent ProRes 4444 MOV export, and full audio preservation on Apple Silicon (M1).

---

## Features
- **100% Local Processing:** Zero cloud uploads, zero telemetry, zero accounts, zero subscriptions, zero paid APIs, zero Docker requirements.
- **Precision Human Mode:** Robust Video Matting (RVM MobileNetV3 - 14.78 MB) running on Apple Silicon Metal Performance Shaders (`mps`). Generates continuous soft alpha mattes (0.0 to 1.0) with fine hair detail preservation and recurrent ConvGRU state vectors for temporal stability without flicker.
- **General Subject Mode:** Point & Box spatial region cutout segmentation for objects, animals, and non-human subjects.
- **Mask Refinement Controls:** Real-time controls for threshold cutoff, erosion/dilation expansion (-20 to +20px), soft edge feathering, temporal smoothing filter, small hole filling, and isolated region removal.
- **Background Replacement:** Transparent background (ProRes 4444 MOV with verified alpha stream or RGBA PNG sequence with manifest), solid colors (custom RGB / green screen), blurred original background, and grayscale video matte.
- **Verified Exports:** Automatic post-render verification via FFprobe ensuring non-zero file sizes, plausible frame counts/durations, preserved audio tracks, and alpha channel validity.
- **Desktop & Tablet Mode:** Dark editing interface with responsive viewport and local network (LAN) sharing toggle.

---

## Getting Started

### Standalone macOS Drag-and-Drop Installation
1. Run `./bundle.sh` to generate `dist/ClearCut Local.app`.
2. Drag `dist/ClearCut Local.app` into `/Applications` or double-click to launch without terminal requirements.

### Quick Start Commands
```bash
./create_dmg.sh          # Build standalone macOS ClearCut-Local.dmg installer image
./bundle.sh              # Build standalone macOS ClearCut Local.app bundle
./setup.sh               # Setup Python venv, install packages, and build frontend
./run.sh                 # Launch FastAPI backend & React frontend
./test.sh                # Run backend unit test suite
./model_test.sh          # Run model compatibility spike on M1 MPS
./smoke_test.sh          # Run end-to-end smoke test with real inference & export verification
./clean.sh               # Clean temporary frame buffers and caches
```

### macOS Launcher
Double-click `ClearCut Local.command` to automatically start the backend, open your web browser, and launch the editor.

---

## Benchmark & CapCut Comparison
See [BENCHMARK.md](file:///Users/andrew/clearcut/BENCHMARK.md) for full rubric and comparative analysis.

> CapCut comparison remains unverified. ClearCut Local provides local processing and additional inspection or export controls, but no comparative visual-quality conclusion has been established.
