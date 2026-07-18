# Known Limitations: ClearCut Local v1.0

1. **First-Frame Subject Initialization:** Precision Human mode optimizes for human subjects. Non-human objects (animals, cars, items) must use General Subject mode.
2. **Single Primary Subject:** The first release targets one primary foreground subject per processing run.
3. **Hardware Acceleration Boundary:** Optimized for Apple Silicon M1/M2/M3 (MPS). Intel Macs or machines without PyTorch MPS will fall back to CPU execution, which processes at ~0.5-1.5 FPS.
4. **Extreme Low Light / High Motion Blur:** Severe motion blur or ultra-low contrast foreground/background boundaries may require manual temporal feathering adjustment.
