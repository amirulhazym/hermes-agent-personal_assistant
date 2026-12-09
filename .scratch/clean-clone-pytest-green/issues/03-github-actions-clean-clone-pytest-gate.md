# Ticket 03: Wire Standalone `pytest` Gate into `.github/workflows/ci.yml`

**Blocked by:** `02-standalone-test-portability-and-deps.md`

## Scope
- Add a dedicated `pytest` job in `.github/workflows/ci.yml` running on `ubuntu-latest` (Python 3.12): checkout, setup-python, `pip install -r requirements-test.txt`, `pytest tests -q`.
- Keep existing `test` (105 med-chain `unittest` + syntax check) and `guards` (`secret-scan`, `pii-review`, `manifest_recompute`, `manifest-validate`) jobs intact.

## Acceptance Criteria
- YAML valid and `tests/guard/test_clean_clone_pytest_policy.py` passes CI workflow assertion.
- Existing `test` and `guards` CI job names preserved without breaking branch protection.
