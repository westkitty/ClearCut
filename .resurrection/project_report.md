# Project Resurrection Report: clearcut

## Identity
- Name: clearcut
- Path: /Users/andrew/clearcut
- Project type: vite_app
- Confidence: 0.75
- Inferred purpose: Purpose could not be inferred confidently from filesystem signals.
- Evidence:
  - Found package.json
  - Found vite.config.ts
  - Found index.html

## Git State
- Summary: Not a Git repository.

## Commands Detected
- [build] npm run build (package.json:scripts.build)
- [run/dev] npm run dev (package.json:scripts.dev)
- [run/dev] npm run preview (package.json:scripts.preview)
- [run/dev] ./run.sh (run.sh)
- [run/dev] npm run dev (vite.config.*)
- [build] npm run build (vite.config.*)

## Fragile Files
- package-lock.json
- package.json
- README.md
- run.sh
- vite.config.ts

## Duplicate Or Stale Candidates
- FINAL_VALIDATION.md

## Secret-Risk Findings
No secret-risk matches detected.

## Recommended Next Actions
1. Back up or review fragile configuration files before any risky changes.
2. Validate the project with the hinted run/dev command: npm run dev
3. Validate the project with the hinted build command: npm run build
4. Read `.resurrection/project_report.md` and make one bounded change at a time.
5. Review the generated handoff before changing code.

## Scan Metadata
- Timestamp: 2026-07-18T22:41:34+00:00
- Scanner version: 1.1.0
