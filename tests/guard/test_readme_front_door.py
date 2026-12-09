"""TDD contract tests for T1.2 README.md Agent Harness front door & sanitized visual assets."""
from __future__ import annotations

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
README = REPO_ROOT / "README.md"

REQUIRED_ASSETS = (
    "docs/assets/hermes-harness-architecture.png",
    "docs/assets/screenshot-ci-actions-green.png",
    "docs/assets/screenshot-clean-clone-pytest.png",
    "docs/assets/screenshot-ops-governance-telemetry.png",
)


def test_readme_leads_with_agent_harness_framing_and_current_badges():
    text = README.read_text(encoding="utf-8")
    top = "\n".join(text.splitlines()[:40])
    assert "AI Agent Harness" in top
    assert "v0.21.0" in top
    assert "SQLite FTS5" in top
    assert "v0.17.0" not in top, "Stale v0.17.0 badge must be removed from README top"
    assert "AGENTS.md` v3" not in top, "Stale AGENTS.md v3 reference must be updated to v4"


def test_readme_contains_honest_verified_metrics_and_no_inflated_claims():
    text = README.read_text(encoding="utf-8")
    assert "13` active scheduled jobs" in text or "13 active scheduled jobs" in text
    assert "29` project-specific" in text or "29 project-specific" in text
    assert "112` skill definitions" in text or "112 skill definitions" in text
    assert "requirements-test.txt" in text
    assert "pytest tests -q" in text
    # Guard against stale / inflated claims
    assert "100+ custom skills" not in text
    assert "206 passing CI runs" not in text
    assert "Total: 27 active cron jobs" not in text
    assert "Private repo · Last updated June 28, 2026" not in text


def test_readme_embeds_all_four_sanitized_visual_assets():
    text = README.read_text(encoding="utf-8")
    for rel in REQUIRED_ASSETS:
        assert rel in text, f"README must embed {rel}"
        asset = REPO_ROOT / rel
        assert asset.is_file(), f"Missing visual asset: {rel}"
        raw = asset.read_bytes()
        assert raw.startswith(b"\x89PNG\r\n\x1a\n"), f"Asset is not a valid PNG: {rel}"
        assert len(raw) > 10_000, f"Asset suspiciously small: {rel} ({len(raw)} bytes)"


def test_readme_has_zero_live_whatsapp_group_jids():
    text = README.read_text(encoding="utf-8")
    assert not re.search(r"1203634\d+", text), "Live WhatsApp group JID must never appear in README"
    assert "@g.us" not in text, "Raw WhatsApp group JID must never appear in README"
