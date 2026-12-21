# ADR: Hermes Multi-Agent Department Router (Group-Per-Department Isolation)

- **Status:** `Live in Production (v1.0.7 Multiplex Profiles)` *(8 active isolated specialist profiles + fail-closed `pre_gateway_dispatch` plugin live on `hermes-gateway.service`; cross-department `HandoffBroker` live tool wiring and per-department SQLite DBs remain next-slice items)*
- **Last Updated:** `2026-12-21` *(Originally authored `2026-12-09` as `Slice v1 Verified`; promoted to Live 8-Department Multiplexing on `2026-12-19/21`)*
- **Governing PRD Decisions:** `DEC-001` through `DEC-010`
- **Implementation Surface:**
  - Config & Personas: [`config/departments.example.yaml`](../../config/departments.example.yaml), [`config/profiles/`](../../config/profiles/) (`8` specialist profiles)
  - Core Python Modules: [`router/registry.py`](../../router/registry.py), [`router/handoff.py`](../../router/handoff.py), [`router/onboarding.py`](../../router/onboarding.py)
  - Live Gateway Hook & Provisioner: [`plugins/department-router/`](../../plugins/department-router/), [`scripts/sync_department_profiles.py`](../../scripts/sync_department_profiles.py)
  - Automated Tests: [`tests/test_router.py`](../../tests/test_router.py), [`tests/test_onboarding.py`](../../tests/test_onboarding.py), [`tests/plugins/test_department_router_plugin.py`](../../tests/plugins/test_department_router_plugin.py)

---

## 1. Context & Constraints

Hermes operates 24/7 on a single **`1.9 GiB RAM` Ubuntu 24.04 VPS** using a local Node.js Baileys `7.0.1` WhatsApp loopback bridge (`127.0.0.1:3000`, zero paid Meta/BSP APIs), Telegram Bot API, Hermes Webapp (`127.0.0.1:9120` behind Caddy `:29800`), Hermes Mobile App, and CLI.

Running 8 always-on separate worker daemons would exhaust the `1.9 GiB` RAM budget, while giving an LLM raw access to WhatsApp group JIDs creates severe cross-chat data leakage and unauthorized outbound message risks. This ADR codifies **Logical On-Demand Department Residency** (`DEC-008`) behind a **fail-closed deterministic Python router** integrated with native `v1.0.7` profile multiplexing.

---

## 2. Live Architecture Flow (`v1.0.7` + `pre_gateway_dispatch`)

![Fail-Closed 8-Department WhatsApp Multiplexing & Isolation](../assets/hermes-multi-agent-routing.png)

<details>
<summary><strong>View Editable Mermaid Flowchart</strong></summary>

```mermaid
flowchart LR
    WA["Inbound WhatsApp Group Event<br/>(chat_id, chat_type)"] --> HOOK["plugins/department-router<br/>pre_gateway_dispatch Hook"]
    HOOK -->|"Read mtime-cached<br/>~/.hermes/secrets/departments.local.yaml"| REG["router/registry.py<br/>DepartmentRegistry.resolve_group_jid()"]
    REG -->|"Unknown, Missing Config,<br/>sandbox, onboarding, disabled"| DENY["Fail-Closed Skip<br/>Log 10-char SHA-256 Fingerprint Only"]
    REG -->|"status=active"| MUX["Native v1.0.7 gateway.profile_routes<br/>8 Isolated Profiles (~/.hermes/profiles/*)"]
    MUX -->|"health_med only"| HBRIDGE["health-default-bridge<br/>mtime_ns Auto-Reload Hook<br/>(max_handoff_depth=0)"]
    MUX -->|"Other Active Depts"| SPEC["Isolated Profile Context<br/>SOUL.md, 28-Cmd Allowlist, external_dirs<br/>4h Idle / 4 AM Reset Policy"]
    SPEC -.->|"Next-Slice Tool Wiring<br/>(@alias only, Zero Raw JID)"| BROKER["router/handoff.py<br/>HandoffBroker (Unit-Tested)"]
    BROKER -->|"Raw JID, Self-Call, Depth > 2,<br/>Disallowed Target, Expired"| REJ["Reject (HandoffPolicyError)"]
    BROKER -->|"Duplicate sha256 Key"| DEDUP["Return Existing Ack (deduplicated=True)"]
    BROKER -->|"Sensitive Action<br/>(prod_change, external_write, deploy, delete)"| HOLD["blocked_awaiting_owner_approval"]
    HOLD -->|"Explicit Owner Approval"| ACK["Atomic JSON Ack<br/>(workspace_root/acks/*.json)"]
    BROKER -->|"Allowed Read/Record Action"| ACK
```

</details>

---

## 3. Live 8-Department Topology & Isolation Matrix

Private live group JIDs live strictly outside Git in `~/.hermes/secrets/departments.local.yaml` (`chmod 600`). Public CI and tests consume sanitized `${ENV}` placeholders from [`config/departments.example.yaml`](../../config/departments.example.yaml).

| Department ID | Alias(es) | Profile Directory | Allowed Handoff Targets | Max Depth | Approval Policy |
| :--- | :--- | :--- | :--- | :---: | :--- |
| `core_pm` | `@core`, `@hermes` | [`profiles/core-pm`](../../config/profiles/core-pm/SOUL.md) | All 7 specialist departments | `2` | `owner_direct_orchestrator` |
| `account_finance` | `@account`, `@finance-agent` | [`profiles/account-expert`](../../config/profiles/account-expert/SOUL.md) | `hermes_system` | `2` | `owner_confirm_external_write` |
| `hermes_system` | `@system`, `@system-agent`, `@ops` | [`profiles/system-expert`](../../config/profiles/system-expert/SOUL.md) | `dev_issues` | `2` | `auto_record_owner_approve_prod_change` |
| `rnd_ai` | `@rnd` | [`profiles/rnd-specialist`](../../config/profiles/rnd-specialist/SOUL.md) | `hermes_system`, `dev_issues` | `2` | `owner_confirm_external_write` |
| `frontend_designer` | `@designer`, `@frontend` | [`profiles/designer-specialist`](../../config/profiles/designer-specialist/SOUL.md) | `dev_issues` | `2` | `owner_confirm_external_write` |
| `health_med` | `@health` | [`profiles/health-specialist`](../../config/profiles/health-specialist/SOUL.md) | *(none)* | `0` | `strict_isolated_health_no_cross_leak` |
| `dev_issues` | `@dev` | [`profiles/dev-specialist`](../../config/profiles/dev-specialist/SOUL.md) | `hermes_system` | `2` | `auto_record_owner_approve_prod_change` |
| `researcher` | `@researcher` | [`profiles/researcher-specialist`](../../config/profiles/researcher-specialist/SOUL.md) | `rnd_ai` | `1` | `read_consult_only` |
| `ai_random` (`sandbox`) | *(none)* | `profiles/sandbox` | *(none)* | `0` | `deny_all` (dropped at ingress) |
| `onboarding_candidate` (`onboarding`) | *(none)* | `profiles/onboarding-gate` | *(none)* | `0` | `onboarding_owner_only` |

---

## 4. Security & Operational Invariants Verified in CI

| Invariant | Enforcement Mechanism | Verified By |
| :--- | :--- | :--- |
| **Deny-by-Default Ingress** | `DepartmentRegistry.resolve_group_jid()` and `plugins/department-router/` reject unknown JIDs, missing registry files, unset `${ENV}` placeholders, and any status other than `active` before prompt construction. | [`tests/test_router.py`](../../tests/test_router.py), [`tests/plugins/test_department_router_plugin.py`](../../tests/plugins/test_department_router_plugin.py) |
| **Zero Raw JID Rule** | Pydantic v2 validators recursively scan `target_alias`, metadata, and arbitrarily nested `payload` dicts to block raw group/LID strings. Gateway skip logs emit only a 10-character SHA-256 fingerprint (`_jid_fingerprint`). | [`tests/test_router.py`](../../tests/test_router.py), [`tests/plugins/test_department_router_plugin.py`](../../tests/plugins/test_department_router_plugin.py) |
| **Strict Health Isolation** | `health_med` locks `allowed_target_departments: []` and `max_handoff_depth: 0`; a non-invasive `health-default-bridge` hook delegates `agent:start` to default-home hooks with `st_mtime_ns` auto-reload without touching Tier 0 files. | [`scripts/sync_department_profiles.py`](../../scripts/sync_department_profiles.py), [`tests/test_router.py`](../../tests/test_router.py) |
| **Profile Config & Allowlist Parity** | `scripts/sync_department_profiles.py` propagates the `28`-command allowlist, `skills.external_dirs` (`~/.agents/skills` + `~/.hermes/skills`), `session_reset` (`idle_minutes: 240`, `at_hour: 4`), active research plugins, and disables unused `qqbot`/`weixin` plugins without file deletions. | [`scripts/sync_department_profiles.py`](../../scripts/sync_department_profiles.py), live VPS `drift=0` check |
| **Loop, Self-Call & Graph Enforcement** | `HandoffBroker` rejects `origin_department_id == target_department_id`, enforces `1 <= depth <= 2`, validates `target_department_id in origin.allowed_target_departments`, and rejects expired requests. | [`tests/test_router.py`](../../tests/test_router.py) |
| **Restart-Safe Idempotency & Approval Hold** | Computes a deterministic `sha256` key over `(source_message_id, origin, target, action)` joined by pipe delimiters, reloads persisted atomic JSON acks (`tmp -> fsync -> os.replace`) on startup, and holds sensitive actions (`prod_change`, `external_write`, `deploy`, `delete`) in `blocked_awaiting_owner_approval`. | [`tests/test_router.py`](../../tests/test_router.py) |
| **Owner-Only Self-Onboarding Gate** | `router/onboarding.py` (`OnboardingManager`) enforces a 4-step guided flow (`role -> alias -> isolation -> owner confirmation`), explicitly rejecting sandbox groups and non-owner triggers. | [`tests/test_onboarding.py`](../../tests/test_onboarding.py) |

---

## 5. Local & CI Verification

```bash
pip install -r requirements-test.txt
pytest tests/test_router.py tests/test_onboarding.py tests/plugins/test_department_router_plugin.py -v
```

All router, onboarding, and plugin tests run on every push and PR in [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml) (`pytest` job) with zero external credentials or live WhatsApp connections.

---

## 6. Honest Rollout Boundary (Live vs. Next Slice)

**Implemented, Tested & Live on VPS (`PR #75`, `#80`, `#81`, `#82`, `#83`):**
- Sanitized 8-department + sandbox + onboarding YAML schema (`config/departments.example.yaml`) and private `chmod 600` live registry (`~/.hermes/secrets/departments.local.yaml`)
- Fail-closed `plugins/department-router/` (`pre_gateway_dispatch` hook with zero raw JID logging)
- Native `v1.0.7` `gateway.profile_routes` multiplexing across all 8 isolated profiles (`config/profiles/*/SOUL.md`, verified `8/8` live WhatsApp group pings and Hermes Mobile App visibility)
- Idempotent profile provisioner (`scripts/sync_department_profiles.py`) with `28`-command allowlist, `skills.external_dirs`, `4h` idle / `4 AM` session reset, and `st_mtime_ns` health bridge
- Standalone unit-tested `HandoffBroker` (`router/handoff.py`) and `OnboardingManager` (`router/onboarding.py`)

**Explicitly Deferred to Next Slice:**
- Wiring `HandoffBroker` into live cross-department LLM tool calls (pending explicit owner approval of cross-group write/dispatch policies)
- Wiring `OnboardingManager` into live unconfigured-group chat triggers
- Per-department isolated SQLite FTS5 databases (`mem_account.db`, `mem_health.db`, `shared_org.db`) and SQLite-backed concurrency locks for `HandoffBroker`
- Optional `volcengine/OpenViking` progressive `L0/L1/L2` context tiering (pending RAM headroom beyond `1.9 GiB`)
