# Implementation Plan: T1.3 GitHub Metadata, Topics & MIT LICENSE

**Date:** 2026-12-09
**Pipeline:** `/xcute` (`FULLY ALLOWED` mode granted `2026-12-09 20:52 MYT`)
**Spec:** `.scratch/repo-metadata-and-license-t13/spec.md`

## Tasks
1. **Red:** Write `tests/guard/test_repo_license.py` asserting root MIT `LICENSE` with Nous Research attribution -> verify failure.
2. **Green:** Write root `LICENSE` (MIT) -> verify `tests/guard/test_repo_license.py` passes.
3. **GitHub Metadata:** Update repo `description` and `topics` via GitHub REST API and verify read-back.
4. **Phase 5:** Commit, run all 5 local guards, push `feat/repo-metadata-and-license-t13`, open PR, wait for green CI (`test`, `pytest`, `guards`), squash-merge, delete remote branch, sync local `main`.
