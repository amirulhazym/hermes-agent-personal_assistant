# Spec: T1.2 Recruiter Front Door (`README.md` Agent Harness Rewrite & Sanitized Visual Assets)

**Date:** 2026-12-09
**Pipeline:** `/xcute` (Phases 1-5)
**Owner Authorization Mode:** **FULLY ALLOWED Autonomous Execution (Granted `2026-12-09 20:04 MYT`)** — Owner explicitly authorized end-to-end execution through Phase 5 completion (including PR creation, CI verification, squash-merge on 100% green CI + all 5 local guards, remote branch cleanup, local `main` sync, and checkpoint ledger sync) while keeping ALL hard safety guardrails active:
- Zero file deletions on VPS / Hermes
- Tier 0 (`MEDICATION-SAFETY-REGIMEN-DESIGN.md`, JIDs, `.scratch/`) strictly `ON HOLD`
- Zero edits to `/home/ubuntu/.hermes/`, `/home/ubuntu/.hermes/hermes-agent/`, or `systemd` services
- Zero raw JIDs (`@g.us`), personal medication compound names, phone numbers, secrets, or personal faces in any added prose or visual asset

## Problem Statement
1. `README.md` currently opens with outdated personal-assistant / WSL2 framing (`v0.17.0` badge, `"27 scheduled jobs"`, `"See AGENTS.md v3"`, `"Private repo · Last updated June 28, 2026"`) instead of showcasing the real **AI Agent Harness & Multi-Channel Operations** engineering proven on the VPS.
2. The repository has **0 visual assets** (`png`/`jpg`/`svg`) across 1,200+ tracked files, depriving technical reviewers and recruiters of an architecture diagram or visual proof on the first screen.
3. `README.md` does not yet surface the newly merged T1.1 clean-clone verification command (`pip install -r requirements-test.txt && pytest tests -q`) or the 100% honest, live-verified December 2026 operational metrics.

## Solution
1. **Add 4 Sanitized Visual Assets under `docs/assets/`:**
   - `docs/assets/hermes-harness-architecture.png` — Owner-approved 4-layer Agent Harness architecture diagram (`v0.21.0`, SQLite FTS5, CI gates, fail-closed router blueprint).
   - `docs/assets/screenshot-ci-actions-green.png` — Live GitHub Actions CI proof showing `test`, `pytest`, and `guards` passing green on `main`.
   - `docs/assets/screenshot-clean-clone-pytest.png` — Sanitized dark-mode terminal verification capture showing clean-clone `pytest tests -q`, med-chain `unittest` gates (`105` tests), and `secret-scan` / `pii-review` / `manifest-validate` (`695/695`) passing.
   - `docs/assets/screenshot-ops-governance-telemetry.png` — Sanitized dark-mode operational telemetry capture showing `v0.21.0`, `13` active scheduled jobs (generic operational categories only), `1,977` sessions / `191,634` messages in SQLite FTS5, Baileys loopback bridge, and `AGENTS.md` v4 governance.
2. **Rewrite Top Fold of `README.md`:**
   - Lead with **Hermes: AI Agent Harness & Multi-Channel Operations System** and updated badges (`v0.21.0`, `Telegram | WhatsApp | CLI`, `SQLite FTS5`, `CI: test + pytest + guards`, `Dogfooded 24/7 Since June 2026`).
   - Embed the architecture diagram and a crisp 3-column / structured visual gallery of the 3 sanitized screenshots right in the executive showcase section.
   - Insert the **100% Honest Verified Metrics Line** (`LIVE-VERIFIED` + `REMOTE-VERIFIED` as of `2026-12-09`) with zero inflated claims (no `"100+ custom skills"`, no `"206 passing CI runs"`, no `"multi-agent live in prod"`).
   - Add a **Clone & Verify in 30 Seconds** section documenting `pip install -r requirements-test.txt && pytest tests -q`, `python -m unittest` med-chain gates, and the explicit upstream-overlay exclusion policy (`tests/conftest.py`).
   - Frame daily personal/wearable/reminder workflows explicitly as a **24/7 dogfooding reliability workload** where missed actions carry real-world failure cost.
   - Fix all stale top-level claims (`v0.17.0` -> `v0.21.0`, `27` -> `13 active scheduled jobs`, `AGENTS.md v3` -> `v4`, `Private repo · June 28, 2026` -> `Public SSOT repo · Dec 2026`) and wrap legacy WSL2-era historical reference cleanly inside a collapsible `<details>` block so zero history is deleted while keeping the front door crisp.

## User Stories
1. As a hiring manager or staff engineer opening this repository, I want to immediately see what Hermes is (AI Agent Harness & Multi-Channel Operations), its architecture diagram, honest verified metrics, and visual CI/ops proof within 20 seconds.
2. As a technical reviewer cloning this repository, I want copy-pasteable commands at the top of `README.md` to verify the standalone `pytest` suite and med-chain `unittest` gates cleanly.
3. As the owner, I want zero personal medical compounds, zero live WhatsApp JIDs, zero secrets, and zero deleted repository history introduced by the front-door polish.

## Implementation Decisions
- **Asset Location:** Store visual assets in `docs/assets/` with crisp relative markdown paths (`docs/assets/<file>.png`) so they render natively on GitHub `main` and forks.
- **Strict Honesty & Evidence Labeling:** Clearly distinguish what is **LIVE** (`v0.21.0`, 13 active jobs, SQLite FTS5, 9 plugins, 112 skill definitions [29 project-specific], 125 scripts, CI `test` + `pytest` + `guards`, `context7` MCP) from what is **ARCHITECTED / NEXT ROLLOUT** (Multi-Agent Department Router `DEC-001`–`DEC-010`).
- **TDD Contract Guard:** Add `tests/guard/test_readme_front_door.py` verifying all 4 embedded `docs/assets/*.png` files exist and are non-empty, stale claims (`v0.17.0` badge, `"27 active cron jobs"`, `"AGENTS.md v3"`, `"100+ custom skills"`) are absent from `README.md`, honest metrics + clean-clone quickstart commands are present, and zero forbidden JIDs (`@g.us`) or raw secrets appear in `README.md`.
- **Manifest Synchronization:** `README.md` is tracked in `docs/reconciliation/v3-source-coverage-manifest.json`; run `manifest_recompute.py` and `manifest-validate.sh` in Phase 5 before pushing.

## Testing Decisions
- **Red -> Green TDD (`tests/guard/test_readme_front_door.py`):** Write failing guard test first, confirm Red, add assets and rewrite `README.md`, confirm Green.
- **Full Verification:** Run all 5 Phase 5 guard scripts (`secret-scan.sh --tree`, `pii-review.py --diff origin/main..HEAD`, `manifest_recompute.py`, `manifest-validate.sh`, `run_contract_tests.sh`), verify `pytest tests -q` passes, and require all 3 GitHub Actions CI jobs (`test`, `pytest`, `guards`) to pass green before squash-merging PR.

## Out of Scope
- Tier 0 (`MEDICATION-SAFETY-REGIMEN-DESIGN.md`, JIDs in historical files, `.scratch/` git tracking) — strictly `ON HOLD`.
- Tier 1.3 (GitHub API repo `description`, `topics`, `LICENSE` file) — handled separately unless requested.
- Tier 2 (`router/` vertical slice) — next track after Tier 1.
