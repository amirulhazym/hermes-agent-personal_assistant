# Spec: Tier 2 — Surgical 1-Slice Multi-Agent Department Router (`Slice v1`)

**Date:** 2026-12-09
**Pipeline:** `/xcute` (Phases 1-5)
**Owner Authorization Mode:** **FULLY ALLOWED Autonomous Execution (`2026-12-09 20:52 MYT`)** — Owner explicitly authorized end-to-end completion of Tier 1.3 and Tier 2 (`T2.1`–`T2.5`) on green CI + 5/5 local guards while preserving all permanent safety guardrails (zero VPS deletions, Tier 0 strictly `ON HOLD`, zero live `~/.hermes` runtime or `systemd` mutations, zero raw JIDs/secrets).

## Problem Statement
The 609-line Multi-Agent Department PRD (`DEC-001` through `DEC-010`) specifies a fail-closed, alias-routed multi-agent department broker, but 0% of `router/` is implemented in the repository. Implementing a full 6-department live Baileys cutover + 3-layer FTS5 DB split in one pass would risk live VPS stability and create unverified surface area. Instead, we need one standalone, clean, fully test-proven vertical slice (`Slice v1`) that proves every core security invariant without touching the live runtime.

## Solution
Implement a standalone, zero-live-risk Python package `router/` backed by a sanitized 2-department YAML template, a Pydantic v2 handoff broker with atomic JSON audit records, 18 unit + negative security tests, and a sanitized public ADR:
1. **`config/departments.example.yaml` (`T2.1`):** 2 active departments (`account_finance`, `hermes_system`) plus 1 explicit `sandbox` non-department (`ai_random`), using `${ENV}` JID placeholders only (`${JID_ACCOUNT}`, `${JID_HERMES_SYSTEM}`, `${JID_SANDBOX}`).
2. **`router/registry.py` (`T2.2`):** Deterministic `DepartmentRegistry` loading YAML + resolving `${ENV}` via injectable env map, resolving `group_jid -> DepartmentConfig` pre-prompt, resolving aliases (`@system-agent`, `@ops`, `@account`, `@finance-agent`), computing `config_sha256`, and **failing closed** on unknown JIDs, unresolved placeholders, raw JIDs passed as aliases, or non-active (`sandbox`) entries.
3. **`router/handoff.py` (`T2.3`):** Pydantic v2 `HandoffRequest`, `HandoffAckRecord`, and `HandoffBroker` enforcing:
   - **Zero Raw JID Rule:** Rejects raw WhatsApp JID/LID markers (`@g.us`, `@s.whatsapp.net`, `@lid`, `1203634...`) anywhere in target or nested payload.
   - **Self-Call Prevention:** Rejects `origin_department_id == target_department_id`.
   - **Loop Depth Cap:** Rejects `depth < 1` or `depth > 2`.
   - **Allowlisted Cross-Dept Graph:** Enforces `target_department_id in origin.allowed_target_departments`.
   - **Deterministic Idempotency:** Computes `sha256(source_message_id|origin|target|action)` and deduplicates retries restart-safely across broker instances.
   - **Owner Approval Gate:** Sensitive/write actions pause in `blocked_awaiting_owner_approval` until explicit owner approval (`approve_handoff`) or denial (`reject_handoff`).
   - **Atomic Auditable Ack Persistence:** Writes structured JSON ack records atomically (`tmp` + `os.replace`) into `<workspace_root>/acks/<request_id>.json` with `reply_to_department_id == origin_department_id`.
4. **`tests/test_router.py` (`T2.4`):** 18 fast unit & negative security tests (10+ negative security cases) covering every invariant above, wired automatically into clean-clone `pytest` and GitHub Actions CI (`pydantic>=2.0` added to `requirements-test.txt`).
5. **`docs/architecture/multi-agent-department-router-adr.md` (`T2.5`):** Sanitized public ADR (`Status: Slice v1 Verified / Full 6-Dept Rollout Deferred`) with Mermaid architecture flow, security invariants table, and verification commands, plus 1-line link update in `README.md`.

## User Stories
1. As an AI platform architect reviewing this repo, I want to inspect a working, standalone, test-proven multi-agent department router with fail-closed security invariants and an ADR that honestly distinguishes Slice v1 from deferred Tier 3 work.
2. As the Hermes operator, I want Tier 2 to remain 100% isolated from the live VPS Baileys bridge, `state.db`, and `systemd` services so zero production regressions can occur.
3. As a reviewer cloning the repo, I want `pip install -r requirements-test.txt && pytest tests/test_router.py -v` (and full `pytest tests -q`) to pass cleanly with zero external credentials or live JIDs.

## Implementation Decisions
- Use Pydantic v2 (`BaseModel`, `field_validator`, `model_validator`) + PyYAML (`yaml.safe_load`) + stdlib (`hashlib`, `json`, `os`, `pathlib`, `re`, `datetime`).
- Add `pydantic>=2.0` to `requirements-test.txt` so CI `pytest` job runs `tests/test_router.py` automatically.
- Keep `router/` strictly standalone (no imports from `/home/ubuntu/.hermes/hermes-agent` and no side effects on live `$HERMES_HOME`).
- Zero raw WhatsApp group JIDs anywhere in config, code, tests, or ADR (use synthetic `group-account-001` style identifiers in unit test env bindings, never real `1203634...` JIDs).

## Testing Decisions
- Strict Red -> Green TDD: write `tests/test_router.py` (18 tests) first -> confirm Red -> implement `config/departments.example.yaml`, `router/registry.py`, `router/handoff.py`, `docs/architecture/multi-agent-department-router-adr.md` -> confirm 18/18 Green.
- Verify clean-clone execution in disposable `/tmp/hermes-clean-test` venv (`pip install -r requirements-test.txt && pytest tests -q`) -> clean up `/tmp/hermes-clean-test`.
- Run all 5 Phase 5 local guard scripts + verify all 3 GitHub Actions CI jobs (`test`, `pytest`, `guards`) pass green.

## Out of Scope (Deferred to Tier 3)
- Live 6-department WhatsApp Baileys gateway cutover.
- Per-department SQLite FTS5 database migration (`mem_account.db`, `mem_health.db`, `shared_org.db`) and Layer 3 semantic/graph providers.
- Custom `hermes_ops_mcp.py` FastMCP server.
- Tier 0 privacy/JID/`.scratch/` review (`ON HOLD`).
