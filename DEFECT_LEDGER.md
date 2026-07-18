# Defect Ledger: ClearCut Local

| Defect ID | Severity | Description & Reproduction | Root Cause | Repair Implemented | Retest Result |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **DEF-001** | High | RVM TorchScript download URL returned HTTP 404 in compatibility spike. | Incorrect repository owner in initial download URL. | Updated download URL to official `PeterL1n/RobustVideoMatting` release asset. | **PASSED** (14.78 MB model downloaded & verified on MPS) |
| **DEF-002** | Medium | NumPy attribute error `np.linalg_norm` during General Subject cutout test. | Syntax typo (`linalg_norm` instead of `linalg.norm`). | Replaced with standard `np.linalg.norm(..., axis=-1)`. | **PASSED** (Cutout engine processes at >100 FPS) |
| **DEF-003** | Medium | TypeScript compilation build error `Cannot find name 'float'`. | Used `float` instead of `number` in React component interface. | Updated `src/components/Viewer.tsx` type annotations to `number`. | **PASSED** (`npm run build` succeeded in 1.02s) |
