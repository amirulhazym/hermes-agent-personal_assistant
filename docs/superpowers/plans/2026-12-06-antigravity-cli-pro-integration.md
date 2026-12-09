# Implementation Plan: Antigravity CLI (`agy`) Pro Integration

**Date:** 2026-12-06
**Pipeline:** `/xcute`
**Spec:** `.scratch/antigravity-cli-pro-integration/spec.md`

## Tasks
1. **Ticket 01 (Auth & Smoke Test):** Headless `tmux` OAuth login for the owner's Google account (email redacted) -> verify `agy models` -> run 1 `agy -p --model ... --effort low --output-format json` smoke test.
2. **Ticket 02 (Skill Activation - TDD):** Write failing parity/v1.5.21-flag test -> copy & update `antigravity-cli` skill in SSOT + live -> re-run pytest (Green).
3. **Ticket 03 (Wiki + GDocs Snapshot):** Write `~/wiki/runbooks/operate-antigravity-cli.md` -> update `~/wiki/index.md` -> pass `lint_md.py` & commit in `~/wiki` -> run `md2ops.py` -> `format_doc_v2.py` -> `verify_doc.py` -> move to verified Hermes Drive folder.
4. **Ticket 04 (Reload & Gates):** Restart `hermes-gateway.service` -> verify WhatsApp `200 connected` (zero `401`), Tavily active, LightClawBot metrics opt-out active -> pass all Phase 5 guards before owner push approval.
