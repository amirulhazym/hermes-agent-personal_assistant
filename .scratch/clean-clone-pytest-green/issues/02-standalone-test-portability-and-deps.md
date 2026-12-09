# Ticket 02: Standalone Test Portability, Clock Fix & `requirements-test.txt`

**Blocked by:** `01-conftest-framework-collection-policy.md`

## Scope
- Add minimal `requirements-test.txt` (`pytest`, `pyyaml`, `requests`).
- Fix hardcoded `/home/ubuntu/hermes-agent-personal_assistant-work/...` paths in `tests/scripts/test_mri_reminder.py` and `tests/plugins/test_git_workflow_guard.py` to relative `REPO_ROOT`.
- Pin deterministic clock `datetime(2026, 11, 24, 16, 38, tzinfo=MYT)` in `tests/scripts/test_if_berbuka_already_broken.py::test_reminder_fire_time_unchanged`.
- Add conditional `pytest.skip(...)` guards ONLY when live VPS paths/services are absent in:
  - `tests/guard/test_antigravity_cli_skill.py`
  - `tests/reconciliation/test_post_push_smoke_cron.py`
  - `tests/reconciliation/test_nightly_plugin.py`
  - `tests/reconciliation/test_runtime_dependency_drift.py`
  - `tests/reconciliation/test_hermes_runtime_reconstruction.py`
  - `tests/reconciliation/test_live_core_drift_regressions.py`
  - Any `tests/reconciliation/test_nightly_closure_workflow.py` clean-venv path dependency uncovered during verification.

## Acceptance Criteria
- Disposable `/tmp/hermes-clean-test` clone with fresh venv (`pip install -r requirements-test.txt`) + isolated `HOME` passes `pytest tests -q` with `0` errors and `0` failures.
- VPS `bash scripts/run_contract_tests.sh` passes 100% with live-VPS assertions still active.
