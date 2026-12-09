# ADR: Hermes Multi-Agent Department Router (Group-Per-Department Isolation)

- **Status:** `Slice v1 Verified` *(2-department standalone router + 18 automated unit/security tests green in CI; Full 6-Department Live Baileys Rollout Deferred to Tier 3)*
- **Date:** `2026-12-09`
- **Governing PRD Decisions:** `DEC-001` through `DEC-010`
- **Implementation Surface:** `config/departments.example.yaml`, `router/registry.py`, `router/handoff.py`, `tests/test_router.py`

---

## 1. Context & Constraints

Hermes operates 24/7 on a single **`1.9 GiB RAM` Ubuntu VPS** using a local Baileys WhatsApp loopback bridge (`127.0.0.1:3000`, zero paid Meta/BSP APIs), Telegram Bot API, and CLI.

Running 6-8 always-on separate worker processes would exhaust the `1.9 GiB` RAM budget, while giving an LLM raw access to WhatsApp group JIDs creates severe cross-chat data leakage and unauthorized outbound message risks. This ADR codifies **Logical On-Demand Department Residency** (`DEC-008`) behind a **fail-closed deterministic Python router**.

---

## 2. Architecture Flow

```mermaid
flowchart LR
    WA["Inbound Group Message (group_jid)"] --> REG["router/registry.py (Pre-Prompt Lookup)"]
    REG -->|"Unknown or status=sandbox"| DENY["Fail-Closed Deny (RoutingDeniedError)"]
    REG -->|"Active DepartmentConfig"| SPEC["Isolated Department Context (Profile + Namespace + Workspace)"]
    SPEC -->|"Cross-Dept Alias (@system-agent)"| BROKER["router/handoff.py (HandoffBroker)"]
    BROKER -->|"Raw JID / Self-Call / Depth > 2 / Disallowed Target / Expired"| REJ["Reject (HandoffPolicyError)"]
    BROKER -->|"Duplicate sha256 Key"| DEDUP["Return Existing Ack (deduplicated=True)"]
    BROKER -->|"Sensitive Action (prod_change / external_write)"| HOLD["blocked_awaiting_owner_approval"]
    HOLD -->|"Explicit Owner Approval"| ACK["Atomic JSON Ack (workspace_root/acks/*.json)"]
    BROKER -->|"Allowed Read/Record Action"| ACK
    ACK -->|"reply_to_department_id == origin"| SPEC
```

---

## 3. Security Invariants Enforced in Slice v1

| Invariant | Enforcement Mechanism | Verified By (`tests/test_router.py`) |
|---|---|---|
| **Deny-by-Default Ingress** | `DepartmentRegistry.resolve_group_jid()` rejects unknown JIDs, unset `${ENV}` placeholders, and `status != "active"` (`sandbox` / `disabled`) before prompt construction. | `test_unknown_group_jid_fails_closed`, `test_sandbox_group_fails_closed`, `test_missing_env_placeholder_fails_closed_at_load` |
| **Zero Raw JID Rule** | Pydantic validators recursively scan `target_alias`, metadata, and arbitrarily nested `payload` structures and reject raw WhatsApp JID/LID patterns. Models only ever reference stable aliases (e.g., `@system-agent`). | `test_zero_raw_jid_in_target_alias_is_rejected`, `test_zero_raw_jid_nested_in_payload_is_rejected`, `test_public_config_and_adr_contain_zero_real_whatsapp_jids` |
| **Loop & Self-Call Prevention** | Rejects `origin_department_id == target_department_id` and enforces `1 <= depth <= 2`. | `test_self_invocation_is_rejected`, `test_depth_exceeding_two_is_rejected`, `test_depth_two_handoff_is_allowed` |
| **Allowlisted Handoff Graph** | Enforces `target_department_id in origin.allowed_target_departments`. | `test_disallowed_target_department_is_rejected` |
| **Restart-Safe Idempotency** | Computes `sha256(source_message_id|origin|target|action)` and reloads existing ack records from disk on startup so Baileys retries never create duplicate records. | `test_duplicate_handoff_in_same_session_deduplicates`, `test_handoff_idempotency_is_restart_safe_across_fresh_broker` |
| **Owner Approval Gate** | Sensitive actions (`prod_change`, `external_write`, `deploy`, `delete`) pause in `blocked_awaiting_owner_approval` until `approve_handoff()` or `reject_handoff()`. | `test_sensitive_action_blocks_for_owner_approval_then_accepts_or_rejects` |
| **Separation of Recording vs. Execution** | Writes an atomic (`tmp` + `fsync` + `os.replace`) JSON acknowledgement in the target department's `workspace_root/acks/` and pins `reply_to_department_id == origin_department_id`. | `test_valid_handoff_writes_atomic_ack_and_pins_reply_to_origin`, `test_expired_handoff_is_rejected` |

---

## 4. Local & CI Verification

```bash
pip install -r requirements-test.txt
pytest tests/test_router.py -v
```

All 18 tests run on every push/PR in `.github/workflows/ci.yml` (`pytest` job) with zero external credentials or live WhatsApp connections.

---

## 5. Honest Rollout Boundary (Deferred to Tier 3)

What is **implemented and verified today (Slice v1)**:
- Sanitized 2-department + 1-sandbox YAML template (`config/departments.example.yaml`, `${ENV}` placeholders only)
- Standalone fail-closed registry (`router/registry.py`) and Pydantic v2 handoff broker (`router/handoff.py`)
- 18 unit & negative security tests (`tests/test_router.py`) gated in GitHub Actions CI

What is **explicitly deferred (Tier 3 — post-Wave 1)**:
- Live 6-department WhatsApp Baileys gateway hook integration
- Per-department SQLite FTS5 databases (`mem_account.db`, `mem_health.db`, `shared_org.db`) and optional Layer 3 semantic/graph memory providers
- Custom read-first `hermes_ops_mcp.py` FastMCP server
