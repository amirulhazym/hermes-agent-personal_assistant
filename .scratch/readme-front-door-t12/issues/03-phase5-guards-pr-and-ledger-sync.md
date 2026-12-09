# Ticket 03: Phase 5 Guard Gates, PR Publication, Merge on Green CI & Ledger Sync

**Blocked by:** `02-readme-executive-front-door-and-tdd-guard.md`

## Scope
- Commit cleanly on `main`, recompute `docs/reconciliation/v3-source-coverage-manifest.json` (`README.md` hash), and verify all 5 Phase 5 guard scripts PASS.
- Push to `feat/readme-front-door-t12`, open PR against `main`, poll CI (`test`, `pytest`, `guards`) until all 3 complete with `conclusion=success`.
- Squash-merge per Owner's explicit `FULLY ALLOWED` authorization (`2026-12-09 20:04 MYT`), delete remote branch, sync local `main` to `origin/main` (`0 ahead / 0 behind`).
- Pull-First update `01-HERMES-LIVE-CHECKPOINT-LEDGER` (Sections A, B, C) documenting `FULLY ALLOWED` mode and T1.2 completion, and push in-place to Google Drive.
