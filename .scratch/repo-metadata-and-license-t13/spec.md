# Spec: T1.3 GitHub Repository Metadata, Topics & Compatible MIT LICENSE

**Date:** 2026-12-09
**Pipeline:** `/xcute` (Phases 1-5)
**Owner Authorization Mode:** **FULLY ALLOWED Autonomous Execution (`2026-12-09 20:52 MYT`)** — Owner explicitly authorized proceeding end-to-end through T1.3 and Tier 2 completion on green CI + 5/5 guards while preserving all hard safety guardrails (zero VPS deletions, Tier 0 ON HOLD, zero live `~/.hermes` or `systemd` mutations).

## Problem Statement
GitHub repository metadata currently reports `description: null`, `topics: []`, and `license: null`, while upstream `NousResearch/hermes-agent` (`LIVE-VERIFIED` at `/home/ubuntu/.hermes/hermes-agent/LICENSE`) is MIT-licensed (`Copyright (c) 2025 Nous Research`).

## Solution
1. Add a root `LICENSE` file using the MIT License with explicit dual copyright attribution (`Copyright (c) 2026 Amirul Hazim Amrin` and `Copyright (c) 2025 Nous Research (upstream Hermes runtime overlays)`), ensuring full upstream MIT compatibility and GitHub SPDX detection.
2. Add TDD guard test `tests/guard/test_repo_license.py` asserting `LICENSE` exists, uses MIT terms, and preserves Nous Research upstream attribution.
3. Set GitHub repository `description` and `topics` (`agent-harness`, `multi-agent`, `ai-agents`, `mcp`, `sqlite-fts5`, `python`, `llm-ops`) via GitHub REST API and verify via public API read-back.

## User Stories
1. As a recruiter or open-source reviewer browsing GitHub, I want a clear repository description, discoverable engineering topics, and a valid MIT license notice with clean upstream attribution.

## Implementation Decisions
- Exact MIT License body so GitHub's Licensee detector registers `spdx_id: MIT`.
- Zero deletions; no modifications to upstream runtime checkout.

## Testing Decisions
- TDD Red -> Green via `tests/guard/test_repo_license.py`.
- All 5 Phase 5 guard scripts + GitHub Actions `test`, `pytest`, `guards` green.

## Out of Scope
- Tier 0 (`ON HOLD`), Tier 2 (`router/` vertical slice — next PR immediately after T1.3).
