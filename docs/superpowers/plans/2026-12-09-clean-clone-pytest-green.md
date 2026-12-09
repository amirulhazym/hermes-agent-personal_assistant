# Implementation Plan: T1.1 Clean-Clone `pytest` Green & CI Gate

**Date:** 2026-12-09
**Pipeline:** `/xcute`
**Spec:** `.scratch/clean-clone-pytest-green/spec.md`
**Locked Decisions:** `Q1:A`, `Q2:A`, `Q3:A`, `Q4:A`

## Pre-Execution Gate (Q1:A)
- Confirm PR #71 (`710ef9bb1dfd7f39b5429a4914551990e445209b`, `feat/skills-diet-supplement-parity`) is merged to `origin/main` (via owner GitHub merge or explicit `APPROVE RELEASE 710ef9bb1dfd7f39b5429a4914551990e445209b`), then run `git fetch origin main && git reset --hard origin/main` so local `main` is `0 ahead / 0 behind` (preserving untracked `.scratch/clean-clone-pytest-green/` and this plan file).

## Bite-Sized TDD Tasks

1. **Task 1 — Collection Policy TDD (`Ticket 01`):**
   - **Red:** Create `tests/guard/test_clean_clone_pytest_policy.py` asserting `UPSTREAM_FRAMEWORK_TEST_PATHS` exists in `tests/conftest.py`, `pytest tests --collect-only -q` exits 0 with 0 errors, `requirements-test.txt` exists with `pytest`/`pyyaml`/`requests`, and `.github/workflows/ci.yml` defines the `pytest` job. Run pytest on it -> confirm failure (Red).
   - **Green (Part 1):** Update `tests/conftest.py` with `UPSTREAM_FRAMEWORK_TEST_PATHS`, `pytest_addoption` (`--include-framework-tests`), and `pytest_ignore_collect`; register `framework` and `vps_live` markers in `pytest.ini`. Re-run collection check -> confirm `0` errors.

2. **Task 2 — Standalone Test Portability (`Ticket 02`):**
   - Create `requirements-test.txt` (`pytest`, `pyyaml`, `requests`).
   - Replace hardcoded `/home/ubuntu/hermes-agent-personal_assistant-work` paths in `tests/scripts/test_mri_reminder.py` and `tests/plugins/test_git_workflow_guard.py` with `Path(__file__).resolve().parents[2]`.
   - Fix clock flake in `tests/scripts/test_if_berbuka_already_broken.py::test_reminder_fire_time_unchanged`.
   - Add surgical conditional `pytest.skip(...)` guards for missing live VPS paths/services in `tests/guard/test_antigravity_cli_skill.py`, `tests/reconciliation/test_post_push_smoke_cron.py`, `tests/reconciliation/test_nightly_plugin.py`, `tests/reconciliation/test_runtime_dependency_drift.py`, `tests/reconciliation/test_hermes_runtime_reconstruction.py`, and `tests/reconciliation/test_live_core_drift_regressions.py` (plus diagnose/fix the 2 bare-venv cases in `test_nightly_closure_workflow.py` without weakening any assertion on VPS).
   - Re-run standalone tests on VPS -> confirm 100% pass.

3. **Task 3 — GitHub Actions CI Integration (`Ticket 03`):**
   - Add `pytest` job to `.github/workflows/ci.yml` (`ubuntu-latest`, Python 3.12, `pip install -r requirements-test.txt`, `pytest tests -q`).
   - Run `tests/guard/test_clean_clone_pytest_policy.py` -> confirm 100% Green!

4. **Task 4 — Disposable Clean-Clone Proof & Phase 5 Guards (`Ticket 04`):**
   - Commit cleanly on local `main`, recompute `docs/reconciliation/v3-source-coverage-manifest.json` if needed (and include updated manifest in commit), verify `manifest-validate.sh` PASS.
   - Clone committed HEAD into `/tmp/hermes-clean-test/repo`, install `requirements-test.txt` into `/tmp/hermes-clean-test/venv`, run `HOME=/tmp/hermes-clean-test/fakehome /tmp/hermes-clean-test/venv/bin/pytest tests -q` (and also verify `python3 -m unittest` med-chain commands), verify `0` errors and `0` failures, then clean up ONLY `/tmp/hermes-clean-test`.
   - Run all 5 Phase 5 guard scripts (`secret-scan.sh --tree`, `pii-review.py --diff origin/main..HEAD`, `manifest_recompute.py`, `manifest-validate.sh`, `run_contract_tests.sh`).
   - Push to `feat/clean-clone-pytest-green`, open PR against `main`, poll CI check-runs (`test`, `pytest`, `guards`) until all green, and **STOP before squash-merge** to request `APPROVE RELEASE <full-sha>`.
   - Update `01-HERMES-LIVE-CHECKPOINT-LEDGER` (Sections A, B, C) via Pull-First.
