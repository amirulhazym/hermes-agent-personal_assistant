# Implementation Plan: Tier 2 Multi-Agent Department Router (`Slice v1`)

**Date:** 2026-12-09
**Pipeline:** `/xcute` (`FULLY ALLOWED` mode granted `2026-12-09 20:52 MYT`)
**Spec:** `.scratch/multi-agent-router-slice-v1/spec.md`

## Bite-Sized TDD Tasks
1. **Red:** Author `tests/test_router.py` (18 positive + negative security tests covering `T2.1`–`T2.5`) -> run `pytest tests/test_router.py` -> confirm Red.
2. **Green (`T2.1`–`T2.3`):** Implement `config/departments.example.yaml`, `router/__init__.py`, `router/registry.py`, `router/handoff.py`, and add `pydantic>=2.0` to `requirements-test.txt`.
3. **Green (`T2.5`):** Author sanitized ADR `docs/architecture/multi-agent-department-router-adr.md` and update the 1-line multi-agent status pointer in `README.md`.
4. **Verify:** Run `pytest tests/test_router.py -v` (18/18 Green), disposable `/tmp/hermes-clean-test` clean-clone run, and all 5 Phase 5 guards (`secret-scan`, `pii-review`, `manifest_recompute`, `manifest-validate`, `run_contract_tests.sh`).
5. **Publish & Sync:** Push `feat/multi-agent-router-slice-v1`, open PR, wait for `test` + `pytest` + `guards` all `success`, squash-merge, delete remote branch, sync local `main`, and update `01-HERMES-LIVE-CHECKPOINT-LEDGER` on Google Drive.
