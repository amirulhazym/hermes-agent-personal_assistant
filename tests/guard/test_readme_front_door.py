"""TDD contract tests for README.md Agent Harness front door, visual assets, table parity & Mermaid hygiene."""
from __future__ import annotations

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
README = REPO_ROOT / "README.md"

REQUIRED_ASSETS = (
    "docs/assets/hermes-harness-architecture.png",
    "docs/assets/hermes-multi-agent-routing.png",
    "docs/assets/hermes-governance-ci-pipeline.png",
    "docs/assets/hermes-v107-live-telemetry.png",
    "docs/assets/screenshot-ci-actions-green.png",
    "docs/assets/screenshot-clean-clone-pytest.png",
    "docs/assets/screenshot-ops-governance-telemetry.png",
)

TABLE_CHECK_DOCS = (
    "README.md",
    "RUNBOOK.md",
    "docs/architecture/multi-agent-department-router-adr.md",
    "docs/git_workflow.md",
    "docs/monitor-stack.md",
    "integrations/README.md",
    "operations/README.md",
)

MERMAID_CHECK_FILES = (
    "README.md",
    "docs/architecture/multi-agent-department-router-adr.md",
    "docs/architecture/diagrams/hermes-system-architecture.mmd",
    "docs/architecture/diagrams/hermes-multi-agent-routing.mmd",
)


def _split_gfm_table_row(row: str) -> list[str]:
    stripped = row.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|") and not stripped.endswith(r"\|"):
        stripped = stripped[:-1]
    return re.split(r"(?<!\\)\|", stripped)


def test_readme_leads_with_agent_harness_framing_and_current_badges():
    text = README.read_text(encoding="utf-8")
    top = "\n".join(text.splitlines()[:40])
    assert "AI Agent Harness" in top
    assert "v1.0.7" in top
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
    assert "department-router" in text
    assert "sync_free_models.py" in text
    # Guard against stale / inflated claims
    assert "100+ custom skills" not in text
    assert "206 passing CI runs" not in text
    assert "Total: 27 active cron jobs" not in text
    assert "Private repo" not in text


def test_readme_embeds_all_sanitized_visual_assets():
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


def test_readme_hygiene_zero_em_dashes_public_ips_or_employer_names():
    text = README.read_text(encoding="utf-8")
    assert "\u2014" not in text, "README must not contain em dashes"
    ipv4_hits = [ip for ip in re.findall(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", text) if ip != "127.0.0.1"]
    assert not ipv4_hits, f"README must not contain non-loopback IPv4 addresses: {ipv4_hits}"
    assert not re.search(
        r"(?i)\b(maistorage|phison|valeris|bersatu\s+capital|public\s+bank|webxloo)\b",
        text,
    ), "README must not contain employer or recruitment-target names"


def test_markdown_tables_have_consistent_column_counts():
    errors: list[str] = []
    for rel in TABLE_CHECK_DOCS:
        lines = (REPO_ROOT / rel).read_text(encoding="utf-8").splitlines()
        in_code = False
        i = 0
        while i < len(lines):
            line = lines[i]
            if line.strip().startswith("```"):
                in_code = not in_code
                i += 1
                continue
            if not in_code and line.strip().startswith("|"):
                block = []
                while i < len(lines) and lines[i].strip().startswith("|"):
                    block.append((i + 1, lines[i]))
                    i += 1
                counts = [(ln, len(_split_gfm_table_row(r)), r) for ln, r in block]
                expected = counts[1][1] if len(counts) > 1 else counts[0][1]
                for ln, c, r in counts:
                    if c != expected:
                        errors.append(f"{rel}:{ln} has {c} cols, expected {expected}: {r[:90]}")
                continue
            i += 1
    assert not errors, "Broken Markdown tables detected:\n" + "\n".join(errors)


def test_mermaid_diagrams_pass_github_syntax_hygiene():
    errors: list[str] = []
    for rel in MERMAID_CHECK_FILES:
        text = (REPO_ROOT / rel).read_text(encoding="utf-8")
        blocks = [text] if rel.endswith(".mmd") else re.findall(r"```mermaid\n(.*?)```", text, re.S)
        assert blocks, f"Expected Mermaid content in {rel}"
        for idx, body in enumerate(blocks, 1):
            lines = [ln.strip() for ln in body.splitlines() if ln.strip()]
            is_seq = lines[0].startswith("sequenceDiagram")
            opens = 0
            closes = 0
            for ln_no, line in enumerate(lines, 1):
                if is_seq:
                    if ";" in line:
                        errors.append(f"{rel} block {idx} L{ln_no}: semicolon breaks GitHub sequenceDiagram: {line}")
                    if re.match(r"^participant\s+\w+\s+as\s+.*[:<>]", line):
                        errors.append(f"{rel} block {idx} L{ln_no}: special char in participant alias: {line}")
                    if re.match(r"^(alt|opt|loop|par|rect|critical|break)\b", line):
                        opens += 1
                    elif line == "end":
                        closes += 1
                else:
                    if line.startswith("subgraph "):
                        opens += 1
                    elif line == "end":
                        closes += 1
            if opens != closes:
                errors.append(f"{rel} block {idx}: unbalanced blocks opens={opens} closes={closes}")
    assert not errors, "Mermaid syntax issues detected:\n" + "\n".join(errors)
