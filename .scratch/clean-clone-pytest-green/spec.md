# Spec: T1.1 Clean-Clone `pytest` Green & CI Integration

**Date:** 2026-12-09
**Pipeline:** `/xcute` (Phase 1 Investigation -> Phase 2 Spec/Tickets/Plan -> Phase 3 Owner Gate -> Phase 4 TDD -> Phase 5 Guards & PR)
**Owner Decisions Locked:** `Q1:A` (merge already-green PR #71 `710ef9bb1dfd7f39b5429a4914551990e445209b` first and sync `main` cleanly before opening T1.1 PR), `Q2:A` (explicit `pytest_ignore_collect` policy in `tests/conftest.py` + opt-in `--include-framework-tests`, zero file deletions), `Q3:A` (full clean-clone green: 0 collection errors AND 0 failures on any machine via relative paths, conditional VPS-live skips, and `requirements-test.txt`), `Q4:A` (wire standalone `pytest` gate into `.github/workflows/ci.yml`).

## Problem Statement
1. Running `pytest tests` on a fresh clone fails immediately during collection:
   - **VPS Hermes runtime venv:** `1,107 collected, 11 errors` because `tests/conftest.py` prepends `PROJECT_ROOT` ahead of `/home/ubuntu/.hermes/hermes-agent`, causing partial Aug 2026 `source-only` overlays (`agent/`, `hermes_cli/`, `gateway/`, `hermes_state.py`) to shadow v0.21.0 framework modules, plus `providers` is not exposed as a top-level package.
   - **True clean clone (`pytest` + `pyyaml`, isolated `HOME`, zero `~/.hermes/hermes-agent`):** `512 collected, 22 errors` (and 100+ failures) across 28 upstream-framework overlay test files whose runtime dependency (`NousResearch/hermes-agent`) lives outside this personal repository.
2. Among the 39 standalone personal/harness/guard/reconciliation test files, a small handful fail on non-VPS machines due to:
   - Two hardcoded VPS repo paths (`tests/scripts/test_mri_reminder.py:5`, `tests/plugins/test_git_workflow_guard.py:9`).
   - A wall-clock test bug in `tests/scripts/test_if_berbuka_already_broken.py::test_reminder_fire_time_unchanged` (missing pinned `now` timestamp, causing `basis_stale=True` after 2026-11-24).
   - Unguarded live-VPS runtime parity assertions (`tests/guard/test_antigravity_cli_skill.py`, `tests/reconciliation/test_post_push_smoke_cron.py`, `tests/reconciliation/test_nightly_plugin.py`, `tests/reconciliation/test_runtime_dependency_drift.py`, `tests/reconciliation/test_hermes_runtime_reconstruction.py`, `tests/reconciliation/test_live_core_drift_regressions.py`).
   - Missing standalone test dependency manifest (`requirements-test.txt` for `pytest`, `pyyaml`, `requests`).
3. `.github/workflows/ci.yml` currently runs only the 105 med-chain `unittest` tests and 4 guards, leaving `pytest` clean-clone health unverified in CI.

## Solution
1. **Zero-Deletion Collection Policy (`tests/conftest.py` & `pytest.ini`):**
   - Define an explicit, auditable tuple `UPSTREAM_FRAMEWORK_TEST_PATHS` in `tests/conftest.py` covering the 28 upstream-framework overlay test paths (`tests/agent`, `tests/cli`, `tests/gateway`, `tests/hermes_cli`, `tests/hermes_state`, `tests/plugins/model_providers`, `tests/providers`, `tests/run_agent`, `tests/test_model_forces_max_completion_tokens.py`).
   - Register `--include-framework-tests` via `pytest_addoption` (and honor `HERMES_INCLUDE_FRAMEWORK_TESTS=1`).
   - Implement `pytest_ignore_collect(collection_path, config)` to exclude `UPSTREAM_FRAMEWORK_TEST_PATHS` by default so standalone `pytest tests` collects with **0 errors** on both clean clones and VPS, without deleting a single tracked overlay or test file.
   - Register custom markers (`framework`, `vps_live`) in `pytest.ini`.
2. **Full Standalone Clean-Clone Portability (`Q3:A`):**
   - Replace hardcoded `/home/ubuntu/hermes-agent-personal_assistant-work/...` paths in `tests/scripts/test_mri_reminder.py` and `tests/plugins/test_git_workflow_guard.py` with `Path(__file__).resolve().parents[2] / ...`.
   - Fix `tests/scripts/test_if_berbuka_already_broken.py::test_reminder_fire_time_unchanged` to pin deterministic clock `datetime(2026, 11, 24, 16, 38, tzinfo=MYT)`.
   - Add surgical `pytest.skip(...)` guards *only* when live VPS runtime paths/services (`/home/ubuntu/.hermes/...`, `systemctl --user hermes-gateway.service`) are absent, matching the existing pattern in `tests/guard/test_med_resolve_supplements.py` so 100% of live-parity checks continue running and asserting on the VPS.
   - Add minimal `requirements-test.txt` declaring standalone test dependencies (`pytest`, `pyyaml`, `requests`).
3. **CI Enforcement (`Q4:A`):**
   - Add a `pytest` job to `.github/workflows/ci.yml` on `ubuntu-latest` (Python 3.12) that installs `requirements-test.txt` and runs `pytest tests -q`, keeping the existing `test` (105 med-chain `unittest`) and `guards` jobs untouched.

## User Stories
1. As a technical reviewer or recruiter cloning this repository on a clean machine, I want `pip install -r requirements-test.txt && pytest tests -q` to collect with 0 errors and pass with 0 failures so I can verify the engineering claims immediately.
2. As the Hermes operator on the live VPS, I want `scripts/run_contract_tests.sh`, `nightly_git_hygiene.py`, all live VPS parity checks, and all 695 rows of `docs/reconciliation/v3-source-coverage-manifest.json` to remain 100% intact with zero files deleted.
3. As a maintainer making future changes, I want GitHub Actions CI to automatically gate every PR on the standalone `pytest` suite alongside the 105 med-chain tests and security/manifest guards so clean-clone regressions can never re-enter `main`.

## Implementation Decisions
- **No Deletions:** `agent/`, `hermes_cli/`, `gateway/`, `hermes_state.py`, and all 28 upstream-framework test files remain untouched in Git and in `v3-source-coverage-manifest.json`.
- **Explicit Policy Over Wildcard Suppression:** Only exact named upstream-overlay paths in `UPSTREAM_FRAMEWORK_TEST_PATHS` are excluded by default; any newly added test directory (such as Tier 2 `tests/test_router.py`) is collected automatically.
- **Live Parity Preserved on VPS:** Conditional skips check real filesystem/service presence (`LIVE_SKILL.is_file()`, `Path("/home/ubuntu/.hermes/hermes-agent").is_dir()`, etc.), never environment-name shortcuts that could accidentally disable checks on the VPS.
- **Manifest Recompute:** Because `tests/conftest.py` and `.github/workflows/ci.yml` (and any touched manifested tests) are tracked in `docs/reconciliation/v3-source-coverage-manifest.json`, Phase 5 runs `manifest_recompute.py` and `manifest-validate.sh` against exact commit SHA.

## Testing Decisions
- **New TDD Contract Test (`tests/guard/test_clean_clone_pytest_policy.py`):**
  - Verifies `UPSTREAM_FRAMEWORK_TEST_PATHS` is defined in `tests/conftest.py` and maps to existing repo paths.
  - Verifies `pytest --collect-only -q` succeeds (exit 0) with 0 collection errors and collects standalone suites (`tests/diet`, `tests/guard`, `tests/huawei`, `tests/infra`, `tests/plugins`, `tests/reconciliation`, `tests/scripts`).
  - Verifies `requirements-test.txt` exists and lists `pytest`, `pyyaml`, and `requests`.
  - Verifies `.github/workflows/ci.yml` includes the standalone `pytest` CI job.
- **Clean-Clone Verification (`/tmp/hermes-clean-test`):**
  - Clone repo into disposable `/tmp/hermes-clean-test/repo`, create clean venv with `requirements-test.txt`, set isolated `HOME=/tmp/hermes-clean-test/fakehome`, verify `pytest tests -q` exits `0` (0 errors, 0 failures), then remove ONLY `/tmp/hermes-clean-test`.
- **VPS Zero-Regression Verification:**
  - Run `bash scripts/run_contract_tests.sh` on VPS with real `HOME` -> 100% PASS (zero unintended skips on VPS).
  - Run all 5 Phase 5 guards (`secret-scan.sh`, `pii-review.py`, `manifest_recompute.py`, `manifest-validate.sh`, `run_contract_tests.sh`).

## Out of Scope
- Tier 0 privacy/JID/`.scratch/` review (strictly `ON HOLD`).
- Tier 1.2 `README.md` rewrite and Tier 1.3 GitHub metadata / `LICENSE` (next separate `/xcute` units).
- Tier 2 multi-agent router vertical slice.
- Any modification to `/home/ubuntu/.hermes/`, `/home/ubuntu/.hermes/hermes-agent/`, or `systemd` services.
