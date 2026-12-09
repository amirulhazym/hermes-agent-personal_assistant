"""Regression guard for antigravity-cli skill v1.5.21 alignment and SSOT/live parity."""
from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

def _has_accessible_file(path: Path) -> bool:
    try:
        return path.is_file()
    except OSError:
        return False

REPO = Path(__file__).resolve().parents[2]
SSOT_SKILL = REPO / "skills/autonomous-ai-agents/antigravity-cli/SKILL.md"
LIVE_SKILL = Path.home() / ".hermes/skills/autonomous-ai-agents/antigravity-cli/SKILL.md"


def test_antigravity_cli_skill_exists_and_matches_live():
    assert SSOT_SKILL.is_file(), f"Missing SSOT skill: {SSOT_SKILL}"
    if not _has_accessible_file(LIVE_SKILL):
        pytest.skip("Live ~/.hermes antigravity-cli skill not present (standalone/CI runner)")
    assert (
        hashlib.sha256(SSOT_SKILL.read_bytes()).hexdigest()
        == hashlib.sha256(LIVE_SKILL.read_bytes()).hexdigest()
    ), "SSOT and live antigravity-cli/SKILL.md hashes diverge"


def test_antigravity_cli_skill_documents_v1521_flags_and_reporting_contract():
    text = SSOT_SKILL.read_text(encoding="utf-8")
    for token in (
        "--model",
        "--effort",
        "--mode",
        "--output-format json",
        "agy models",
        "gemini-4-neon-medium",
        "gemini-4-hydrogen-low",
        "Model executed:",
    ):
        assert token in text, f"Missing required v1.5.21 contract token: {token}"
    assert "no `--output-format json`" not in text, "Stale v0.2.0 claim must be removed"
