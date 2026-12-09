# Implementation Plan: T1.2 `README.md` Agent Harness Front Door & Sanitized Visual Showcase

**Date:** 2026-12-09
**Pipeline:** `/xcute` (Phases 1-5)
**Spec:** `.scratch/readme-front-door-t12/spec.md`
**Owner Authorization Mode:** **FULLY ALLOWED Autonomous Execution** (`2026-12-09 20:04 MYT`, pre-approved through Phase 5 completion & merge on 100% green CI + 5/5 local guards)

## Bite-Sized TDD Tasks

1. **Task 1 — Visual Assets (`Ticket 01`):**
   - Upload `hermes-harness-architecture.png` -> `docs/assets/hermes-harness-architecture.png`.
   - Generate/capture 3 high-DPI sanitized PNG screenshots via Playwright/Chromium on VPS: `screenshot-ci-actions-green.png`, `screenshot-clean-clone-pytest.png`, `screenshot-ops-governance-telemetry.png`.
   - Verify PNG integrity, dimensions, and zero PII/JID/medical/secret leakage.

2. **Task 2 — TDD Contract Test (Red -> Green) & `README.md` Rewrite (`Ticket 02`):**
   - **Red:** Create `tests/guard/test_readme_front_door.py` checking asset existence, no stale `v0.17.0` / `27 active cron jobs` / `AGENTS.md v3` claims, presence of verified metrics & clean-clone quickstart, and zero `@g.us` JIDs in `README.md`. Run pytest -> confirm Red.
   - **Green:** Rewrite `README.md` top section cleanly while preserving legacy WSL2 history inside `<details>`. Re-run `tests/guard/test_readme_front_door.py` -> confirm Green.

3. **Task 3 — Phase 5 Guards, PR Publication, Merge on Green CI & Ledger Sync (`Ticket 03`):**
   - Commit on `main`, run `manifest_recompute.py` + amend, run all 5 guard scripts (`secret-scan.sh --tree`, `pii-review.py --diff origin/main..HEAD`, `manifest_recompute.py`, `manifest-validate.sh`, `run_contract_tests.sh`).
   - Push `feat/readme-front-door-t12`, open PR, wait for all 3 CI checks (`test`, `pytest`, `guards`) == `success`, squash-merge, delete remote branch, sync local `main` (`0 ahead / 0 behind`).
   - Pull-First update `01-HERMES-LIVE-CHECKPOINT-LEDGER` (Sections A, B, C) documenting `FULLY ALLOWED` mode and T1.2 completion, push in-place to Drive.
