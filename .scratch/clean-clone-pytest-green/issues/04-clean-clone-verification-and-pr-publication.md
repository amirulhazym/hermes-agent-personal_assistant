# Ticket 04: End-to-End Clean-Clone Verification, 5 Guard Gates & Protected PR

**Blocked by:** `03-github-actions-clean-clone-pytest-gate.md`

## Scope
- Run full disposable `/tmp/hermes-clean-test` clone verification (and clean up ONLY `/tmp/hermes-clean-test`).
- Run all 5 Phase 5 guard scripts (`secret-scan.sh --tree`, `pii-review.py --diff origin/main..HEAD`, `manifest_recompute.py`, `manifest-validate.sh`, `run_contract_tests.sh`).
- Push to `feat/clean-clone-pytest-green`, open PR against `main`, poll GitHub Actions until `test`, `pytest`, and `guards` are all `success`.
- **STOP right before squash-merging to `main`** and present exact full candidate SHA for `APPROVE RELEASE <full-sha>`.
- Update `01-HERMES-LIVE-CHECKPOINT-LEDGER` (Sections A, B, C) via Pull-First.

## Acceptance Criteria
- All 5 local guard scripts PASS and all GitHub Actions PR checks (`test`, `pytest`, `guards`) are green.
- PR open and awaiting owner's `APPROVE RELEASE <full-sha>` (zero unapproved merges to `main`).
