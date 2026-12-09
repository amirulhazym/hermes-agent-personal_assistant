# Ticket 01: Explicit Upstream-Framework Collection Policy in `tests/conftest.py` & `pytest.ini`

**Blocked by:** None (starts after PR #71 `710ef9bb1dfd7f39b5429a4914551990e445209b` merge & `main` sync per `Q1:A`)

## Scope
- Write failing TDD contract test `tests/guard/test_clean_clone_pytest_policy.py`.
- Add `UPSTREAM_FRAMEWORK_TEST_PATHS`, `pytest_addoption` (`--include-framework-tests`), and `pytest_ignore_collect` in `tests/conftest.py` (preserving all existing hermetic & live-system guard fixtures untouched).
- Register `framework` and `vps_live` markers in `pytest.ini`.

## Acceptance Criteria
- `pytest tests --collect-only -q` exits `0` with `0` collection errors in both VPS Hermes venv and bare venv.
- Zero tracked overlay or test files deleted.
- New tests added under `tests/` (e.g. `tests/guard/test_clean_clone_pytest_policy.py`) are collected automatically.
