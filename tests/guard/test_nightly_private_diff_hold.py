"""Regression test: an excluded private path must not crash the nightly audit.

Bug reproduced 2026-12-09 23:55 MYT (`nightly-git-hygiene`, run
`20261209T155547Z-ae61a7606496-...`):

    File "nightly_git_hygiene.py", line 1018, in _inspect_git
        result["holds"].append("private uncommitted files present (SOUL.md); ...")
    KeyError: 'holds'

`_inspect_git` built its result dict without a `"holds"` key but appended to it
whenever `has_private_diff` was true (i.e. whenever `SOUL.md` sat untracked in
`git status`). The whole 23:55 audit died before writing any receipt, so the
00:25 remediation job and the 01:55 watchdog both had no primary evidence.

The existing suite never caught it because `_make_repo()` fixtures only create
`.scratch/` files — no fixture ever included an `EXCLUDED_PRIVATE_PATHS` entry.
"""
from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
MODULE_PATH = REPO_ROOT / "scripts" / "nightly_git_hygiene.py"
SPEC = importlib.util.spec_from_file_location("nightly_git_hygiene_private_hold_tests", MODULE_PATH)
assert SPEC and SPEC.loader
HYGIENE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = HYGIENE
SPEC.loader.exec_module(HYGIENE)


def _git(repo: Path, *args: str) -> str:
    out = subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        capture_output=True,
        text=True,
    )
    return out.stdout.strip()


def _make_clean_repo(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "main")
    _git(repo, "config", "user.email", "t@example.com")
    _git(repo, "config", "user.name", "t")
    (repo / "README.md").write_text("base\n", encoding="utf-8")
    _git(repo, "add", "README.md")
    _git(repo, "commit", "-q", "-m", "base")
    return repo


def test_private_untracked_path_is_recorded_as_hold_not_a_crash(tmp_path):
    """`SOUL.md` untracked => has_private_diff true => no KeyError, hold recorded."""
    repo = _make_clean_repo(tmp_path)
    (repo / "SOUL.md").write_text("private persona\n", encoding="utf-8")

    snapshot = HYGIENE._inspect_git(repo, HYGIENE._as_myt(None))

    assert snapshot["git_state"]["has_private_diff"] is True
    assert snapshot["git_state"]["is_effective_clean"] is True
    assert snapshot["git_state"]["excluded_private_paths"] == ["SOUL.md"]
    assert isinstance(snapshot["holds"], list), "result dict must always carry a holds list"
    assert any("SOUL.md" in hold for hold in snapshot["holds"])


def test_clean_repo_still_carries_empty_holds_list(tmp_path):
    """The initialised key must not fabricate a hold on a genuinely clean tree."""
    repo = _make_clean_repo(tmp_path)

    snapshot = HYGIENE._inspect_git(repo, HYGIENE._as_myt(None))

    assert snapshot["git_state"]["is_clean"] is True
    assert snapshot["git_state"]["has_private_diff"] is False
    assert snapshot["holds"] == []
