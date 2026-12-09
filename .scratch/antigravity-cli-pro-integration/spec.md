# Spec: Antigravity CLI (`agy`) Pro Integration, Skill Activation & Wiki/GDocs Runbook

**Date:** 2026-12-06
**Pipeline:** `/xcute` (Phase 2 Spec -> Phase 3 Owner Approval Gate -> Phase 4 Execution -> Phase 5 SSOT PR)
**Owner Decisions Locked:** Q1:A, Q2:A (+ Google Docs publish to respective Drive folder), Q3:A (owner's Google AI Pro account, email redacted), Q4: Execute `agy` end-to-end then reload gateway.

## Problem Statement
1. `/home/ubuntu/.local/bin/agy` (`v1.5.21`) is installed on `VM-0-17-ubuntu` and present on `hermes-gateway.service` `PATH`, but is currently unauthenticated (`agy models` fails with `Please sign in`).
2. The official `antigravity-cli` skill in `~/.hermes/hermes-agent/optional-skills/autonomous-ai-agents/antigravity-cli/` is neither activated in `~/.hermes/skills/` nor tracked in SSOT, and its `SKILL.md` (dated 2026-09-01) is stale relative to `agy v1.5.21` (claims `--output-format json` does not exist and omits `--effort` and `--mode`).
3. There is no beginner-friendly, portfolio-ready runbook in `~/wiki/runbooks/` (or rendered Google Docs snapshot in Drive) explaining exact `agy` commands, flags (`-p`, `--model`, `--effort`, `--mode`, `--output-format json`), model verification, and Hermes WhatsApp/Telegram invocation examples.

## Solution
1. Authenticate `/home/ubuntu/.local/bin/agy` (`v1.5.21`) interactively via headless `tmux` OAuth flow using owner's Google AI Pro account (email redacted), keeping credentials strictly inside `agy`'s native store (100% ToS-compliant, zero token extraction).
2. Verify live model catalog via `agy models` and run one smoke test with explicit `--model`, `--effort`, and `--output-format json`.
3. Install and update `antigravity-cli` skill in both SSOT (`skills/autonomous-ai-agents/antigravity-cli/`) and live (`~/.hermes/skills/autonomous-ai-agents/antigravity-cli/`), aligning it with `v1.5.21` flags and adding an explicit model-reporting rule (always pass `--model` when requested and echo the exact executed model).
4. Author `~/wiki/runbooks/operate-antigravity-cli.md` (following `SCHEMA.md`, registered in `~/wiki/index.md`, passing `lint_md.py`, committed in `~/wiki`), and publish a formatted snapshot to Google Docs in the respective Hermes Drive folder using the deterministic `md2ops.py -> format_doc_v2.py -> verify_doc.py` (C11 `--expect-source`) pipeline.
5. Reload `hermes-gateway.service` so the new `antigravity-cli` skill, Tavily REST API fix, and LightClawBot metrics opt-out are all active live.

## User Stories
1. As the owner (`amirulhazym`), I want `agy` authenticated with my Google AI Pro account (email redacted) via native OAuth so that Hermes can run heavy tasks via `agy -p` within ToS.
2. As the owner, I want the `antigravity-cli` skill updated for `v1.5.21` so that Hermes explicitly passes `--model`, `--effort`, `--mode`, and `--output-format json` and reports which model actually executed.
3. As a beginner building an AI Engineer showcase, I want a clear command cheat sheet in `~/wiki/runbooks/operate-antigravity-cli.md` and a published Google Doc in my Hermes Drive folder so I can reference and explain the architecture clearly.

## Implementation Decisions
- Auth flow: detached `tmux` session (`agy-auth`) launching bare `agy` -> capture OAuth URL -> owner signs in on phone browser with the owner's Google account (email redacted) and pastes auth code -> feed code into `tmux` -> verify via `agy models` -> kill `tmux` session.
- Skill path: `skills/autonomous-ai-agents/antigravity-cli/SKILL.md` + `references/cli-docs.md` (SSOT + live parity).
- Wiki path: `~/wiki/runbooks/operate-antigravity-cli.md` (matches `verb-object.md` rule in `~/wiki/SCHEMA.md`), indexed under `## Operations & Runbooks` in `~/wiki/index.md`.
- GDocs publish: one-way snapshot with `--source "Source: runbooks/operate-antigravity-cli.md @ <short-sha>"` verified via `verify_doc.py` (`exit 0`) and moved into the verified Hermes Drive folder ID.

## Testing Decisions
- Auth & catalog verification: `agy models` exits `0` and lists live Pro models; one `agy -p` smoke test exits `0` with `--model` and `--output-format json`.
- Skill regression test: automated pytest verifying `antigravity-cli/SKILL.md` exists in SSOT & live with identical SHA-256, documents `--model`, `--effort`, `--mode`, `--output-format json`, and contains no stale "no `--output-format json`" claim.
- Wiki lint: `python3 ~/wiki/lint_md.py` passes and `grep -L "^---"` returns empty.
- GDocs verification: `verify_doc.py DOC_ID --manifest ... --expect-source ...` exits `0` and `google_api.py drive get DOC_ID` confirms target parent folder ID.
- Post-restart verification: `hermes-gateway.service` active, WhatsApp `/health` `HTTP 200 connected` (`0` 401 errors), LightClawBot `HTTP 502` metrics stopped, Tavily active.

## Out of Scope
- Wiring `agy` as a raw `/model` provider via OAuth token extraction (prohibited by current Antigravity ToS; deferred until Google's official Connect with Gemini release).
- Auto-pushing to `origin/main` without explicit owner approval.
