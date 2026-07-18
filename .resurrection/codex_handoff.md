# Codex Handoff: clearcut

Read this handoff and project_report.md first.

## Project Identity
- Name: clearcut
- Path: /Users/andrew/clearcut
- Purpose: Purpose could not be inferred confidently from filesystem signals.

## Current Git State
- Not a Git repository.
- Latest commit: n/a

## Detected Project Type
- Type: vite_app
- Confidence: 0.75
- Evidence:
  - Found package.json
  - Found vite.config.ts
  - Found index.html

## Likely Commands
- [build] npm run build
- [run/dev] npm run dev
- [run/dev] npm run preview
- [run/dev] ./run.sh
- [run/dev] npm run dev
- [build] npm run build

## Fragile Files
- package-lock.json
- package.json
- README.md
- run.sh
- vite.config.ts

## Duplicate Or Stale Candidates
- FINAL_VALIDATION.md

## Secret-Risk Warning Summary
No secret-risk matches detected.

## Top 5 Recommended Next Actions
1. Back up or review fragile configuration files before any risky changes.
2. Validate the project with the hinted run/dev command: npm run dev
3. Validate the project with the hinted build command: npm run build
4. Read `.resurrection/project_report.md` and make one bounded change at a time.
5. Review the generated handoff before changing code.

## Strict Codex Instruction Block

Read this handoff and project_report.md first.
Make one bounded change only.
Do not rewrite the project.
Do not delete or reorganize files.
Inspect existing files before editing.
Run the smallest relevant validation command available.
If validation cannot be run, explain why.
Report changed files, commands run, test results, and remaining risks.
