# Hermes: AI Agent Harness & Multi-Channel Operations System

[![Runtime](https://img.shields.io/badge/Hermes%20Runtime-v1.0.7%20(Python%203.14.9)-356AC3)](https://github.com/NousResearch/hermes-agent)
[![Channels](https://img.shields.io/badge/Channels-WhatsApp%20%7C%20Telegram%20%7C%20Webapp%20%7C%20Mobile%20%7C%20CLI-26A5E4)](#architecture--end-to-end-data-flow)
[![Multi-Agent](https://img.shields.io/badge/Multi--Agent-8%20Isolated%20Profiles%20(Live)-6F42C1)](#live-multi-agent-department-architecture)
[![Memory](https://img.shields.io/badge/Memory-SQLite%20FTS5%20Session%20Store-003B57?logo=sqlite&logoColor=white)](#measured-operational-benchmarks--evidence)
[![CI](https://img.shields.io/github/actions/workflow/status/amirulhazym/hermes-agent-personal_assistant/ci.yml?branch=main&label=CI%20(test%20%2B%20pytest%20%2B%20guards))](https://github.com/amirulhazym/hermes-agent-personal_assistant/actions/workflows/ci.yml)
[![Status](https://img.shields.io/badge/Dogfooded%2024%2F7%20Since-June%202026-2EA043)](#product-overview--problem-statement)
[![License](https://img.shields.io/badge/License-MIT-2EA043)](LICENSE)

**A 24/7 AI agent harness and multi-channel operations system extending Nous Research Hermes (`v1.0.7`, Python `3.14.9`) with fail-closed 8-department WhatsApp multiplexing, deterministic safety hooks, automated CI/manifest release governance, and self-monitoring operations on a constrained `1.9 GiB RAM` Ubuntu VPS.**

[Overview](#product-overview--problem-statement) | [Ownership Boundary](#what-i-engineered-vs-upstream-runtime) | [Architecture](#architecture--end-to-end-data-flow) | [Multi-Agent Router](#live-multi-agent-department-architecture) | [Workflows](#representative-workflows--concrete-examples) | [Decisions & Trade-Offs](#design-decisions-alternatives--trade-offs) | [Benchmarks & Proof](#measured-operational-benchmarks--evidence) | [Quick Verification](#clone--verify-in-30-seconds) | [Docs Map](#repository-documentation-map)

> **Verified Repository & Live Runtime Snapshot (`main @ 4c215b5ade`, Dec 2026):** 3-job GitHub Actions CI green (`test`, `pytest`, `guards`) | `105` CI med-chain `unittest` cases + `22` clause-bound hook parser tests + standalone clean-clone `pytest` suite (`0` collection errors) | `10` tracked custom plugins + live community/upstream plugins | `8` live multiplexed department profiles (`core-pm`, `account-expert`, `system-expert`, `rnd-specialist`, `designer-specialist`, `health-specialist`, `dev-specialist`, `researcher-specialist`) | `13` active scheduled jobs (`21` total configured) | `112` skill definitions (`29` project-specific) | `695/695` SHA-256 source-coverage manifest verified | `drift_check.sh` PASS (`drift=0`) | `60`-day clean SQLite FTS5 active store (`341` sessions / `26,913` messages in `234 MB` post-rebuild from `1,983+` cumulative sessions / `3.55 GiB`).

---

## Product Overview & Problem Statement

Running an AI assistant as an interactive chat window is easy. Running one reliably 24/7 inside everyday messaging platforms, where missed reminders, cross-chat data leaks, silent token expiry, runaway disk growth, or unreviewed shell commands carry real consequences, requires harness engineering rather than prompt tweaking.

**Hermes (`hermes-agent-personal_assistant`)** solves four concrete operational problems on a single `~$0.84/month` (`~$10.08/year`), `1.9 GiB RAM` Ubuntu 24.04 VPS:

1. **Unified Multi-Channel Access Without App Sprawl:** Operates across WhatsApp (local loopback Baileys `7.0.1` bridge on `127.0.0.1:3000`, zero paid Meta API fees), Telegram, Hermes Webapp (`127.0.0.1:9120` behind Caddy HTTPS `:29800`), Hermes Mobile App, and CLI using shared durable memory (`MEMORY.md`, `USER.md`) and indexed SQLite FTS5 history.
2. **Department Isolation Without Process Explosion:** Routes 8 dedicated specialist workspaces over one WhatsApp bot account using native `v1.0.7` profile multiplexing (`gateway.profile_routes`) gated by a fail-closed `pre_gateway_dispatch` plugin (`plugins/department-router/`), avoiding the RAM overhead of running 8 separate gateway daemons.
3. **Deterministic Safety Where LLMs Should Not Guess:** Moves time-critical scheduling, multi-timestamp event parsing, state persistence, wearable energy calculations, and release verification out of probabilistic LLM prompts into deterministic, unit-tested Python scripts and lifecycle hooks with atomic writes and backup rotation.
4. **Reproducible Single-SSOT Operations (`AGENTS.md` v4):** Prevents live-server configuration drift through a `695`-entry SHA-256 source-coverage manifest (`docs/reconciliation/v3-source-coverage-manifest.json`), automated nightly Git hygiene (`23:55 MYT`), bounded remediation (`00:25 MYT`), independent health monitoring (`scripts/health_check.py`), and exact-SHA human release approval (`APPROVE RELEASE <full-sha>`).

### Intended Users, Use Cases & Operational Value

| Audience / Operator Role | Concrete Workflow | Harness Safeguard & Measurable Value |
| :--- | :--- | :--- |
| **Daily Multi-Channel Operator** | Chat across WhatsApp, Telegram, Webapp, and Mobile with shared long-term memory and searchable past transcripts | `MEMORY.md` + `USER.md` + SQLite FTS5 (`session_search`) + `4h` idle / `4 AM` daily reset via `hermes-session-reset-policy` |
| **Department Specialist Workspaces** | Separate WhatsApp groups for ops (`@system`), dev (`@dev`), R&D (`@rnd`), design (`@designer`), finance (`@account`), research (`@researcher`), and strictly isolated `@health` | Deny-by-default `pre_gateway_dispatch` routing; unknown/sandbox groups dropped with SHA-256 fingerprint logging only (zero raw JIDs logged) |
| **24/7 Reliability & Automation Workload** | Scheduled reminders, wearable cloud telemetry sync (`09:30 / 15:00 / 23:50 MYT`), and daily reporting where missed alerts carry real failure cost | Deterministic `no_agent: true` scripts (`$0` LLM spend), clause-bound parser (`hooks/med-auto-confirm/handler.py`), atomic `tmp -> fsync -> os.replace` writes |
| **Software / AI Systems Reviewer** | Clone repo on a clean machine, inspect architecture, and run standalone tests and security guards without VPS credentials | Clean-clone `pytest tests -q`, `105` CI med-chain `unittest` cases + `22` parser tests, secret scan, PII diff screen, and `695/695` manifest check in `< 30 seconds` |

---

## What I Engineered vs. Upstream Runtime

This repository extends, patches, hardens, and operates the open-source **Nous Research Hermes Agent (`v1.0.7`, MIT)** runtime rather than claiming to have built the base LLM inference loop from scratch.

| Layer | Owned by Upstream (`NousResearch/hermes-agent v1.0.7`) | Engineered, Patched & Operated Here (`hermes-agent-personal_assistant`) |
| :--- | :--- | :--- |
| **Core Runtime & Overlays** | Python `3.14.9` CLI/gateway daemon (`hermes_cli.main gateway run`), base SQLite `state.db` schema, upstream Webapp (`dist-webapp`), base Baileys bridge (`bridge.js`). | `4` minimal, SHA-256-pinned `v1.0.7` surgical overlay patches ([`docs/reconciliation/hermes-v107-runtime-lock.json`](docs/reconciliation/hermes-v107-runtime-lock.json)): fail-closed auxiliary LLM middleware, `GoalManager.resume()` counter reset, stable `@whiskeysockets/baileys@7.0.1` pin, and persistent `SESSION_DIR/wa-version.json` + `keepAliveIntervalMs=25000` reconnect hardening (down from 13 overlays on `v0.21.0`). |
| **Multi-Agent Routing & Profiles** | Native `gateway.multiplex_profiles`, `gateway.profile_routes`, and `pre_gateway_dispatch` hook surface. | Fail-closed [`router/registry.py`](router/registry.py), Pydantic v2 [`router/handoff.py`](router/handoff.py), 4-step [`router/onboarding.py`](router/onboarding.py), [`plugins/department-router/`](plugins/department-router/), `8` specialist personas ([`config/profiles/`](config/profiles/)), and idempotent [`scripts/sync_department_profiles.py`](scripts/sync_department_profiles.py) inheriting `28`-command allowlists, `skills.external_dirs`, `4h` idle + `4 AM` session reset, and an `st_mtime_ns` auto-reloading health bridge hook. |
| **Plugins, Hooks & Research Stack** | Plugin loader interface, hook event bus, bundled default skills. | `10` tracked custom plugins (`department-router`, `gemini-r6b3-guardrail`, `git-workflow-guard`, `google-workspace-commands`, `hybrid-web`, `lightclawbot`, `model-providers`, `nightly-git-closure`, `search-cascade`, `trafilatura`), clause-bound multi-clock [`hooks/med-auto-confirm/handler.py`](hooks/med-auto-confirm/handler.py), `29` project-specific skills (`112` total), `11`-key Tavily rotation + DDGS cascade, `Agent Reach 1.6.2` (`uv 0.14.0`, Exa + Jina Reader), and `context7` read-only docs MCP. |
| **Operations, Cost & Reliability** | None (upstream only ships its own framework tests). | Independent Bearer-authenticated [`scripts/health_check.py`](scripts/health_check.py) (RAM + swap tracking, 6h dedup, HTML-escaped Telegram fallback, dynamic Python `3.14` venv discovery), daily `05:15 MYT` [`scripts/sync_free_models.py`](scripts/sync_free_models.py) (`75` live models discovered, `11` synced aliases), stdlib-only [`huawei-health-sync/`](huawei-health-sync/README.md) telemetry pipeline, and `3.55 GiB -> 206.51 MB` SQLite `state.db` disaster recovery. |
| **Governance & CI Safety Gates** | None. | [`AGENTS.md`](AGENTS.md) v4 single-SSOT constitution, `/xcute` 5-phase TDD pipeline ([`skills/operator/xcute/SKILL.md`](skills/operator/xcute/SKILL.md)), 3-job GitHub Actions CI (`test` + clean-clone `pytest` + `guards`), `secret-scan.sh`, `pii-review.py`, `695`-entry SHA-256 reconciliation manifest, `drift_check.sh`, and `23:55 / 00:25 / 01:55 MYT` nightly hygiene + autofix + watchdog loop. |

---

## Architecture & End-to-End Data Flow

![Hermes: Multi-Channel Agent Harness & Operations Architecture](docs/assets/hermes-harness-architecture.png)

*Editable architecture diagram sources: [`docs/architecture/diagrams/hermes-system-architecture.mmd`](docs/architecture/diagrams/hermes-system-architecture.mmd), [`docs/architecture/diagrams/hermes-multi-agent-routing.mmd`](docs/architecture/diagrams/hermes-multi-agent-routing.mmd), and [`docs/architecture/diagrams/hermes-architecture.archify.yaml`](docs/architecture/diagrams/hermes-architecture.archify.yaml).*

```mermaid
flowchart TB
    subgraph CH["1. Channel & Client Ingress"]
        WA["WhatsApp Groups & DM<br/>Local Baileys 7.0.1 Bridge (127.0.0.1:3000)"]
        TG["Telegram Bot API<br/>Admin & Alerts"]
        WEB["Hermes Webapp (127.0.0.1:9120)<br/>Caddy HTTPS (:29800) + Mobile App"]
        CLI["Local / SSH CLI & Cron Scheduler<br/>13 Active Jobs (11 no_agent)"]
    end

    subgraph GW["2. Fail-Closed Admission & Profile Multiplexer (hermes-gateway.service, v1.0.7 / Py 3.14.9)"]
        DR["plugins/department-router<br/>pre_gateway_dispatch Hook<br/>(mtime-cached departments.local.yaml)"]
        DENY["Fail-Closed Drop<br/>Unknown / Sandbox / Onboarding<br/>SHA-256 Fingerprint Log Only"]
        MUX["Native v1.0.7 gateway.profile_routes<br/>8 Isolated Profiles + 28-Cmd Allowlist<br/>4h Idle / 4 AM Session Reset"]
    end

    subgraph CORE["3. Agent Execution, Deterministic Hooks & Research Tools"]
        HOOKS["Lifecycle Hooks<br/>med-auto-confirm (clause-bound)<br/>health-default-bridge (mtime reload)"]
        SKILLS["112 Skills (29 Custom) via external_dirs<br/>/xcute, /med-tracker, /diet-tracker"]
        WEBSTACK["Research & Extraction Stack<br/>search-cascade (11-key Tavily + DDGS)<br/>hybrid-web (Trafilatura/Crawl4AI/Jina)<br/>Agent Reach 1.6.2 (uv) + context7 MCP"]
        LLM["Multi-Provider LLM Router<br/>Codex OAuth / DeepSeek / GMI / Free Tiers<br/>scripts/sync_free_models.py (05:15 MYT)"]
    end

    subgraph STORE["4. Durable Memory & State Persistence"]
        DB["SQLite WAL + FTS5 (state.db)<br/>60-Day Active Window (234 MB)<br/>341 Sessions / 26,913 Messages"]
        MEM["Shared & Profile Memory<br/>MEMORY.md + USER.md + Profile SOUL.md"]
        SEC["Private Secrets Outside Git<br/>~/.hermes/.env, secrets/departments.local.yaml<br/>~/secrets/huawei_tokens.json (chmod 600)"]
    end

    subgraph OPS["5. Independent Ops, Telemetry & Release Governance"]
        HC["scripts/health_check.py (Linux Cron)<br/>Bridge Bearer Auth, RAM+Swap, 6h Dedup"]
        HW["huawei-health-sync (09:30/15:00/23:50 MYT)<br/>Watch Fit 4 Pro -> Dynamic BMR/TDEE"]
        CI["AGENTS.md v4 + Nightly Hygiene (23:55/00:25/01:55 MYT)<br/>3-Job CI + 695-Entry SHA-256 Manifest + drift=0"]
    end

    WA --> DR
    TG --> MUX
    WEB --> MUX
    CLI --> MUX
    DR -->|"Denied / Sandbox"| DENY
    DR -->|"Active Department"| MUX
    MUX --> HOOKS
    MUX --> SKILLS
    MUX --> WEBSTACK
    MUX --> LLM
    MUX <--> DB
    MUX <--> MEM
    DR -.->|"Read-Only chmod 600"| SEC
    HC -.->|"GET /health + Fallback Alert"| WA
    HC -.->|"HTML-Escaped Fallback"| TG
    HW -.->|"Atomic JSON"| MEM
    CI -.->|"Hash-Checked Deploy + Drift Gate"| GW
```

### Runtime Request Lifecycle

1. **Ingress & Authentication:** Inbound messages enter through the local Baileys loopback bridge (`127.0.0.1:3000`, authenticated via per-session `.bridge-token`), Telegram long polling, Caddy-proxied HTTPS Webapp (`:29800 -> 127.0.0.1:9120`), or scheduled cron triggers.
2. **Fail-Closed Group Admission (`pre_gateway_dispatch`):** Before any LLM prompt is constructed, `plugins/department-router/__init__.py` inspects WhatsApp group events against `~/.hermes/secrets/departments.local.yaml` (cached by `st_mtime_ns`, stored strictly outside Git with `chmod 600`). Unknown, disabled, onboarding, or sandbox groups are immediately dropped with only a 10-character SHA-256 chat fingerprint logged.
3. **Profile Resolution & Context Hydration:** Allowed groups route via native `v1.0.7` `gateway.profile_routes` to their isolated profile home (`~/.hermes/profiles/<profile>/`) with dedicated `SOUL.md`, inherited `28`-command allowlist, `skills.external_dirs`, `4h` idle / `4 AM` reset policy, and shared or isolated memory boundaries.
4. **Deterministic Hooks Before LLM Reasoning:** Lifecycle hooks (such as `hooks/med-auto-confirm/handler.py`, bridged into `health-specialist` via `health-default-bridge` with `st_mtime_ns` hot-reload) run deterministic parsers and atomic state updates before the model responds.
5. **Model Execution & Persistence:** Inference routes across configured providers and synced aliases (`scripts/sync_free_models.py`), tool calls obey `300s` HITL approvals and SSRF guards, and transcripts persist to SQLite WAL/FTS5 (`state.db`).

---

## Live Multi-Agent Department Architecture

Instead of running 8 memory-hungry daemons on `1.9 GiB RAM`, Hermes implements **Logical On-Demand Department Residency (`DEC-008`)** using native `v1.0.7` profile multiplexing paired with deterministic Python routing modules (`router/registry.py`, `router/handoff.py`, `router/onboarding.py`) and idempotent provisioning (`scripts/sync_department_profiles.py`). Full decision record: [`docs/architecture/multi-agent-department-router-adr.md`](docs/architecture/multi-agent-department-router-adr.md).

| Department ID | Alias(es) | Isolated Profile (`config/profiles/`) | Approval & Isolation Policy | Status |
| :--- | :--- | :--- | :--- | :--- |
| `core_pm` | `@core`, `@hermes` | `profiles/core-pm` | `owner_direct_orchestrator` (depth `<= 2`) | **Live** |
| `account_finance` | `@account`, `@finance-agent` | `profiles/account-expert` | `owner_confirm_external_write` | **Live** |
| `hermes_system` | `@system`, `@system-agent`, `@ops` | `profiles/system-expert` | `auto_record_owner_approve_prod_change` | **Live** |
| `rnd_ai` | `@rnd` | `profiles/rnd-specialist` | `owner_confirm_external_write` | **Live** |
| `frontend_designer` | `@designer`, `@frontend` | `profiles/designer-specialist` | `owner_confirm_external_write` | **Live** |
| `health_med` | `@health` | `profiles/health-specialist` | **`strict_isolated_health_no_cross_leak` (`max_handoff_depth: 0`, `allowed_target_departments: []`)** | **Live** |
| `dev_issues` | `@dev` | `profiles/dev-specialist` | `auto_record_owner_approve_prod_change` | **Live** |
| `researcher` | `@researcher` | `profiles/researcher-specialist` | `read_consult_only` (`max_handoff_depth: 1`) | **Live** |
| `ai_random` | *(none)* | `profiles/sandbox` | `deny_all` (dropped at `pre_gateway_dispatch`) | **Denied (Fail-Closed)** |
| `onboarding_candidate` | *(none)* | `profiles/onboarding-gate` | `onboarding_owner_only` (4-step `router/onboarding.py` state machine) | **Unit-Tested / Ready** |

### Security Invariants Enforced Across `router/` & `plugins/department-router/`

- **Deny-by-Default Ingress:** Rejects unknown group JIDs, unset `${ENV}` placeholders, and any status other than `active` before prompt construction.
- **Zero Raw JID Rule:** Pydantic v2 validators recursively scan `target_alias`, metadata, and nested `payload` dicts in `HandoffRequest` to block raw group or LID identifiers from entering LLM prompts or cross-department handoffs.
- **Strict Health Isolation:** `health_med` enforces `allowed_target_departments: []` and `max_handoff_depth: 0`, preventing health context from leaking into non-health departments.
- **Restart-Safe Idempotency & Approval Hold:** `HandoffBroker` hashes `sha256(source_message_id|origin|target|action)`, reloads persisted atomic JSON acks (`tmp -> fsync -> os.replace`) across restarts, blocks self-calls and `depth > 2`, and pauses sensitive actions (`prod_change`, `external_write`, `deploy`, `delete`) in `blocked_awaiting_owner_approval`.

---

## Representative Workflows & Concrete Examples

### Workflow A: Fail-Closed Multi-Department WhatsApp Dispatch
1. A message arrives in an unapproved public group (`status: sandbox`).
2. `plugins/department-router/__init__.py` resolves `chat_id` against `departments.local.yaml`, receives `RoutingDeniedError(reason="sandbox_denied")`, logs `chat_fp=<10-char-sha256>` (never the raw JID), and returns `{"action": "skip"}`. Zero LLM tokens are consumed.
3. A message arrives in the authorized `@system` group. The plugin returns `{"action": "allow"}`, `gateway.profile_routes` loads `profiles/system-expert`, injects `config/profiles/system-expert/SOUL.md` plus the inherited `28`-command allowlist and `external_dirs` skills (`/xcute`), and executes inside that isolated session namespace.

### Workflow B: Deterministic Clause-Bound Multi-Timestamp Parsing (`hooks/med-auto-confirm/handler.py`)
When a single WhatsApp message reports multiple events with different timestamps (for example, a fasting meal timestamp alongside a separate confirmation timestamp such as `"makan 1.30pm ... cc jam 3.15pm"`):
1. Naive whole-message regexes previously captured the first timestamp (`13:30`) instead of the target clause (`15:15`) or misread colloquial 12-hour Malay times.
2. `_extract_med_clause_text()` isolates the target event clause before parsing, preserves compact formats (`jam 610`), bare colloquial hours (`jam 4`), and explicit AM/PM (`jam 3.15pm`), and fails closed (`HOLD`) on ambiguous multi-item messages rather than silently corrupting state.
3. Verified across `73/73` CI integration tests and `22/22` dedicated unit/regression tests (`hooks/med-auto-confirm/test_med_auto_confirm.py`).

### Workflow C: Source-First Release & Nightly Hygiene Governance (`AGENTS.md` v4)
1. Changes are developed on the sole SSOT repository (`/home/ubuntu/hermes-agent-personal_assistant-work`) using `/xcute` TDD slices.
2. Before PR publication, all 5 local guards run: `secret-scan.sh --tree`, `pii-review.py --diff`, `manifest_recompute.py`, `manifest-validate.sh` (`695/695`), and `run_contract_tests.sh`.
3. GitHub Actions verifies all 3 parallel jobs (`test`, `pytest`, `guards`); squash-merge to `main` requires explicit exact-SHA approval (`APPROVE RELEASE <full-sha>`).
4. Runtime deployment runs hash-checked `scripts/deploy_hermes_runtime.py` followed by `scripts/monitor/drift_check.sh` (`drift=0`). Every night at `23:55 MYT`, `scripts/nightly_git_hygiene.py` audits git delta, guards, and stale branches, followed by bounded `nightly-autofix-30m` (`00:25 MYT`) and the `01:55 MYT` closure watchdog.

---

## Project Evolution & Key Engineering Decisions

| Period | Milestone | Concrete Engineering Change |
| :--- | :--- | :--- |
| **June 2026** | Initial WSL2 Prototype | Built local WhatsApp Baileys + Telegram dual-channel assistant on Windows 11 WSL2, validated cross-platform shared memory (`MEMORY.md` + `USER.md`), and established zero-cost DDGS search. |
| **July 2026** | Ubuntu 24.04 VPS Migration | Migrated from WSL2 to an always-on `1.9 GiB RAM` Singapore VPS (`~$10.08/yr`) under `systemd`, added `hybrid-web` (`Trafilatura` + `Crawl4AI`), `11`-key Tavily rotation, and deterministic safety-chain engine (`scripts/med_chain/`). |
| **Aug - Nov 2026** | Single-SSOT Governance (`AGENTS.md` v4) & Wearable Sync | Consolidated branch sprawl into one SSOT repo with `695`-entry SHA-256 reconciliation manifest, nightly hygiene/autofix/watchdog crons, and stdlib-only [`huawei-health-sync/`](huawei-health-sync/README.md) with workout reconstruction and dynamic BMR/TDEE. |
| **Early Dec 2026** | Baileys `7.0.1` Soak, Clean-Clone CI & Router Slice v1 | Upgraded Baileys to `7.0.1` with single-flight reconnect and on-disk `wa-version.json` pin (`58.4h` soak, `0` `401` revocations); achieved clean-clone `pytest` green in CI (`PR #72`, `#76`); shipped standalone `router/` Slice v1 (`PR #75`, `18/18` security tests). |
| **16 Dec 2026** | SQLite `state.db` Incident Recovery (`C-01`) | Recovered from `3.55 GiB` unbounded DB corruption via MD5-verified Google Drive cold backup and clean 60-day rebuild (`206.51 MB`, `94.3%` size reduction, `PRAGMA integrity_check = ok`). |
| **19 Dec 2026** | Upstream Upgrade to `v1.0.7` (Python `3.14.9`) & Live 8-Dept Multiplexing | Audited 13 `v0.21.0` patches in staging, retired 8 obsolete patches, rebased 4 surgical overlays (`PR #79`), enabled Webapp `:9120` behind Caddy `:29800` + Mobile App, and wired live 8-profile routing + `department-router` plugin (`PR #80`, `#81`, `#82`). |
| **21 Dec 2026** | Post-v1.0.7 Hardening & Zero-Drift Reconciliation (`PR #83`) | Shipped clause-bound multi-clock parser, 8-profile config/allowlist/`external_dirs` inheritance, `4h` idle / `4 AM` session reset (`hermes-session-reset-policy`), `Agent Reach 1.6.2` (`uv`), daily `05:15 MYT` `sync_free_models.py`, and achieved `drift_check.sh` PASS (`drift=0`). |

### Design Decisions, Alternatives & Trade-Offs

| Decision | Chosen Approach | Alternative(s) Rejected | Concrete Engineering Trade-Off |
| :--- | :--- | :--- | :--- |
| **Multi-Agent Topology (`DEC-008`)** | Single gateway process + native `v1.0.7` `profile_routes` + fail-closed `pre_gateway_dispatch` plugin | 8 separate Docker/systemd worker daemons | Fits comfortably inside `1.9 GiB RAM` (`~718 MB` available) with strict per-profile isolation, at the cost of sharing one host process restart boundary. |
| **WhatsApp Transport** | Local Node.js Baileys `7.0.1` loopback bridge (`127.0.0.1:3000`) + disk `wa-version.json` pin | Official Meta WhatsApp Cloud API / Twilio BSP | `$0` messaging cost and personal group support, trading off unofficial protocol risk (mitigated via single-flight backoff, version pinning, and Telegram alert fallback). |
| **Upstream Customization Strategy** | `4` SHA-256-pinned `.patch` overlays on top of untouched upstream `v1.0.7` (`hermes-v107-runtime-lock.json`) | Long-lived Git fork merging upstream history | Keeps upgrades clean (`8/13` patches dropped cleanly during `v0.21.0 -> v1.0.7`) and prevents merge-history pollution in the personal SSOT repo. |
| **Deterministic Automation vs. LLM Agents** | `no_agent: true` cron scripts + regex/state hooks (`med-auto-confirm`, `huawei-health-sync`, `health_check.py`) | LLM-driven cron prompts for every tick | Eliminates token burn (`$0`) and hallucinated timestamps on critical schedules, requiring explicit unit tests when natural-language edge cases evolve. |
| **Context Storage Today vs. Future** | SQLite WAL/FTS5 (`60`-day active window) + compact `MEMORY.md` / `USER.md` | Running a heavy vector DB or OpenViking daemon on the `1.9 GiB` VPS now | Preserves RAM headroom (`~718 MB` free) and zero extra service failure modes; defers `volcengine/OpenViking` progressive `L0/L1/L2` context tiering until larger host RAM or sidecar capacity is warranted. |

---

## Technology Stack & Component Responsibilities

| Layer | Technology / Version | Responsibility | Rationale |
| :--- | :--- | :--- | :--- |
| **Core Agent Runtime** | Nous Research Hermes `v1.0.7` (Python `3.14.9`) | Gateway event loop, tool dispatch, profile multiplexing, Webapp (`:9120`), Mobile connector | Model-agnostic, MIT-licensed harness with native `pre_gateway_dispatch` and multi-profile routing |
| **Messaging & Reverse Proxy** | Baileys `7.0.1` (Node.js loopback `:3000`), `python-telegram-bot 22.8`, Caddy (`:29800`) | WhatsApp group/DM transport, Telegram admin/alerts, HTTPS TLS termination for Webapp & Mobile App | Zero paid messaging APIs; loopback-only internal ports (`:3000`, `:9120`) behind authenticated Caddy reverse proxy |
| **Routing & Validation** | Python `3.12+` / `3.14.9`, Pydantic v2, PyYAML | Fail-closed group registry (`router/registry.py`), handoff policy broker (`router/handoff.py`), onboarding state machine (`router/onboarding.py`) | Strong schema validation and recursive Zero-Raw-JID enforcement before any LLM sees inbound data |
| **Memory & State** | SQLite WAL + FTS5 (`state.db`), Markdown buffers (`MEMORY.md`, `USER.md`), atomic JSON | 60-day full-text searchable transcripts, cross-channel durable profile, crash-safe automation state | Zero external database server RAM overhead on a `1.9 GiB` host |
| **Web Research & MCP** | `search-cascade` (11-key Tavily + DDGS), `hybrid-web` (`Trafilatura` + `Crawl4AI` + Jina), `Agent Reach 1.6.2` (`uv 0.14.0`), `context7` MCP | Cost-efficient search failover, static vs. JS web extraction, read-only official library docs | Avoids paying for single-vendor scraping while keeping Playwright memory leaks bounded |
| **Model Providers** | OpenAI Codex OAuth, DeepSeek V4.1, GMI Cloud, OpenRouter / free tiers (`scripts/sync_free_models.py`) | Primary reasoning, fast low-cost fallback, automated daily `05:15 MYT` alias discovery & dead-OAuth repair | Prevents silent outages when free-tier model slugs rotate or OAuth tokens expire |
| **CI, Testing & Governance** | GitHub Actions, `pytest >= 8.0`, `unittest`, Bash/Python guards, SHA-256 manifest | 3-job automated CI (`test`, `pytest`, `guards`), secret/PII gating, `695`-file drift detection | Guarantees clean-clone reproducibility and prevents unreviewed runtime mutations |

---

## Measured Operational Benchmarks & Evidence

All metrics below are directly measured on this repository or the live Ubuntu 24.04 VPS (`VM-0-17-ubuntu`), with exact scope and date labeled:

| Metric / Verification | Measured Result | Scope & Evidence Source |
| :--- | :--- | :--- |
| **SQLite `state.db` Recovery (`2026-12-16`)** | `3.55 GiB -> 206.51 MB` (**`94.3%` reduction**); currently `234 MB` (`341` sessions, `26,913` messages in 60-day active window; `1,983+` cumulative pre-rebuild) | Live `PRAGMA integrity_check = ok` + MD5-verified Google Drive cold backup (`e3b44e6f...`) |
| **Live VPS Resource Footprint (`2026-12-21`)** | `1.9 GiB` total RAM (`~718 MB` available, `310 MiB` swap used), `40 GB` disk (`6.0 GB` free / `85%` used) running 4/4 platforms + 8 profiles + Caddy + Webapp | Direct read-only `free -h`, `df -h`, and `systemctl --user status hermes-gateway.service` |
| **Baileys `7.0.1` Stability Soak (`2026-12-04`)** | **`58.4 hours`** continuous soak through natural `503` and `428` reconnects with **`0` `401` session revocations**; `22/22` reconnect unit tests passing | [`patches/upstream-hermes/README.md`](patches/upstream-hermes/README.md) (`2026-12-04_whatsapp-bridge-baileys-701.patch`) |
| **Huawei Health Workout Calibration (`2026-11-16`)** | `322.2 kcal` reconstructed vs. `325 kcal` official Huawei Health mobile app (**`0.86%` variance** on 70-min indoor cycle @ `59.0 kg`) | [`huawei-health-sync/README.md`](huawei-health-sync/README.md) (`tests/huawei/test_workout_attribution.py`) |
| **Daily Free-Model Discovery (`2026-12-21`)** | **`75` live models discovered** (`gmi: 73`, `deepseek: 2`), **`11` aliases synced** across root + all 8 isolated profiles, dead Nous OAuth aliases auto-repaired | [`scripts/sync_free_models.py`](scripts/sync_free_models.py) (`05:15 MYT` cron) |
| **SSOT-to-Runtime Drift (`2026-12-21`)** | **`drift=0` PASS** across all managed runtime paths + `695/695` SHA-256 manifest validation | `bash scripts/monitor/drift_check.sh` + `scripts/guard/manifest-validate.sh` |
| **Automated Test Gates (`2026-12-21`)** | `32` med-chain unit + `73` med-chain integration + `22` clause-bound parser unit (`127` unittest cases) + full clean-clone `pytest` suite (`0` collection errors) + `3/3` CI jobs green | `.github/workflows/ci.yml` (`main @ 4c215b5ade`) |

### Visual Operational Proof (Sanitized Captures)

> *Note: The three operational screenshots below were captured during the Dec 2026 Tier 1 release baseline; refreshed `v1.0.7` Webapp/Mobile and 8-department live captures are tracked in the screenshot refresh checklist.*

#### 1. GitHub Actions CI & Security Gates (`test` + `pytest` + `guards` Green on `main`)
![GitHub Actions CI & Security Gates](docs/assets/screenshot-ci-actions-green.png)

#### 2. Clean-Clone Reproducibility & 5-Guard Release Gate
![Clean-Clone Pytest and 5-Guard Verification](docs/assets/screenshot-clean-clone-pytest.png)

#### 3. Live 24/7 VPS Operations, Schedule & Governance Telemetry (Sanitized)
![Sanitized Live VPS Operations & Governance Telemetry](docs/assets/screenshot-ops-governance-telemetry.png)

---

## Testing Strategy & Clean-Clone Verification

### Clone & Verify in 30 Seconds

Any reviewer can clone this repository on a fresh Linux, macOS, or Windows machine (no VPS runtime, private config, or API keys required) and run the full standalone test and governance suites:

```bash
git clone https://github.com/amirulhazym/hermes-agent-personal_assistant.git
cd hermes-agent-personal_assistant

# 1. Standalone clean-clone pytest suite (0 collection errors, 0 failures)
python3 -m venv .venv
.venv/bin/pip install -r requirements-test.txt
.venv/bin/pytest tests -q

# 2. Deterministic safety-chain & clause-bound parser unittest suites (32 + 73 + 22 = 127 tests)
python3 -m unittest discover -s scripts/med_chain/tests -p "test_*.py"
python3 -m unittest scripts.test_chain_adapter scripts.test_chain_llm scripts.test_effective_done scripts.test_cc_atomic scripts.test_dexa_dose_dataflow hooks.med-auto-confirm.test_time_parse
python3 -m unittest hooks.med-auto-confirm.test_med_auto_confirm

# 3. Security & 695-entry SHA-256 source-coverage manifest guards
bash scripts/guard/secret-scan.sh --tree
bash scripts/guard/manifest-validate.sh docs/reconciliation/v3-source-coverage-manifest.json HEAD
```

### How Hermetic Test Isolation Works (`tests/conftest.py`)

- **Clean-Clone Collection Policy:** `28` upstream `NousResearch/hermes-agent` overlay test paths (`UPSTREAM_FRAMEWORK_TEST_PATHS`) are excluded by default on standalone clones so `pytest tests -q` passes with zero external checkout. Pass `--include-framework-tests` (or set `HERMES_INCLUDE_FRAMEWORK_TESTS=1`) when testing against a mounted upstream runtime.
- **Credential & Environment Isolation:** `_hermetic_environment` automatically strips credential-shaped env vars (`*_API_KEY`, `*_TOKEN`, `*_SECRET`, etc.), redirects `HERMES_HOME` to a per-test `tmp_path`, pins `TZ=UTC` / `LANG=C.UTF-8` / `PYTHONHASHSEED=0`, and disables AWS IMDS lookups.
- **Live-System Signal Guard (`_live_system_guard`):** Intercepts `os.kill`, `os.killpg`, `subprocess.*`, `os.system`, and `asyncio.create_subprocess_*` during tests so an unmocked test can never accidentally send `SIGTERM` or `systemctl restart` to the live `hermes-gateway.service`.

### 3-Job GitHub Actions CI Matrix (`.github/workflows/ci.yml`)

| CI Job | Runner | Commands Enforced | Gate Purpose |
| :--- | :--- | :--- | :--- |
| **`test`** | `ubuntu-latest` (Python `3.12`) | `32` med-chain unit + `73` isolated integration `unittest` + `py_compile` + `bash -n` syntax checks | Deterministic safety-chain & hook regression gate |
| **`pytest`** | `ubuntu-latest` (Python `3.12`) | `pip install -r requirements-test.txt && pytest tests -q` | Clean-clone portability across router, onboarding, plugin, scripts, reconciliation, and guard suites |
| **`guards`** | `ubuntu-latest` | `secret-scan.sh --tree`, `pii-review.py --diff`, `manifest_recompute.py`, `manifest-validate.sh` (`695/695`) | Blocks secrets, email/phone PII leaks, and unrecorded manifest drift |

---

## Security, Privacy, Deployment & Operating Costs

### 7-Layer Defense-in-Depth Security Model

| Layer | Enforcement Mechanism | Verification Surface |
| :--- | :--- | :--- |
| **1. Channel & Group Admission** | Fail-closed `plugins/department-router/` (`pre_gateway_dispatch`) + platform user allowlists | `tests/test_router.py`, `tests/plugins/test_department_router_plugin.py` |
| **2. Zero Raw JID Isolation** | Pydantic v2 recursive validators reject group/LID strings in handoffs; logs emit 10-char SHA-256 fingerprints only | `router/handoff.py`, `plugins/department-router/__init__.py` |
| **3. Execution & Command Controls** | `28`-command inherited `command_allowlist`, `300s` HITL approval gates, SSRF RFC 1918/loopback blocks | `scripts/sync_department_profiles.py`, runtime `config.yaml` |
| **4. Secret & State Separation** | Private `.env`, `departments.local.yaml`, and `~/secrets/huawei_tokens.json` live strictly outside Git (`chmod 600` / `chmod 700`); `SOUL.md` untracked | `.gitignore`, `scripts/guard/secret-scan.sh` |
| **5. Automated Pre-Merge Guards** | `secret-scan.sh --tree` + `pii-review.py --diff` + `695`-entry SHA-256 manifest check in CI | `.github/workflows/ci.yml` (`guards` job) |
| **6. Controlled Promotion & Rollback** | Exact-SHA human approval (`APPROVE RELEASE <full-sha>`), hash-checked `deploy_hermes_runtime.py`, and `rollback_restore.sh` | [`AGENTS.md`](AGENTS.md), [`docs/rollback-restore.md`](docs/rollback-restore.md) |
| **7. Independent Watchdog & Auth** | Linux cron `scripts/health_check.py` uses per-session `.bridge-token` Bearer auth, RAM+swap thresholds, and HTML-escaped Telegram fallback | `tests/scripts/test_health_check.py` |

### Live VPS Topology & Deployment Workflow

| Component | Live VPS Path (`Ubuntu 24.04 | Python 3.14.9 | 1.9 GiB RAM`) |
| :--- | :--- |
| **SSOT Repository (Sole Dev Repo)** | `/home/ubuntu/hermes-agent-personal_assistant-work` |
| **Hermes Runtime Home (`$HERMES_HOME`)** | `/home/ubuntu/.hermes` (`config.yaml`, `state.db`, `profiles/`, `cron/`, `backups/`) |
| **Upstream Framework Checkout (Deployment-Managed)** | `/home/ubuntu/.hermes/hermes-agent` (`v1.0.7` + 4 pinned overlays; Webapp `:9120` behind Caddy `:29800`) |
| **Private Secrets (Outside Git)** | `~/.hermes/.env`, `~/.hermes/secrets/departments.local.yaml`, `~/secrets/huawei_tokens.json` (`chmod 600`) |

Deployment follows a strict, non-destructive flow (see [`RUNBOOK.md`](RUNBOOK.md) and [`docs/git_workflow.md`](docs/git_workflow.md)):
1. Merge verified PR to `main` after all 3 CI jobs pass and exact-SHA approval is granted.
2. Sync SSOT repo on VPS (`git pull --ff-only origin main`).
3. Deploy hash-verified managed files via `scripts/deploy_hermes_runtime.py` and sync native profiles via `scripts/sync_department_profiles.py`.
4. Confirm zero drift (`bash scripts/monitor/drift_check.sh` -> `PASS drift=0`) and run `scripts/health_check.py --dry-run`.

### Transparent Operating Cost Profile

| Cost Item | Service / Setup | Typical Monthly Spend |
| :--- | :--- | :--- |
| **24/7 Always-On Compute** | Ubuntu 24.04 VPS (`2 vCPU / 1.9 GiB RAM / 40 GB SSD`, Singapore) | `~$0.84 / mo` (`~$10.08 / yr`) |
| **WhatsApp, Telegram, Webapp & Mobile** | Local Baileys `7.0.1` loopback bridge + Telegram Bot API + Caddy HTTPS | `$0.00 / mo` |
| **Deterministic Crons & Wearable Sync** | `11` of `13` active jobs run `no_agent: true` (health, med chain, Huawei sync, git hygiene, logrotate) | `$0.00 / mo` |
| **Web Search & Extraction** | `11`-key Tavily free-tier pool + DDGS + Trafilatura + Crawl4AI + Jina Reader + Agent Reach `1.6.2` | `$0.00 / mo` |
| **LLM Inference** | Daily synced free/fast tiers (`scripts/sync_free_models.py`) + Codex OAuth + DeepSeek V4.1 fallback | `~$0.60 - $3.00 / mo` (usage-dependent) |

---

## Known Limitations, Technical Debt & Grounded Roadmap

Retaining honest engineering boundaries and unresolved operational debt:

1. **Cross-Department Handoff Broker Live Tool Wiring (Next Slice):** Inbound fail-closed admission (`plugins/department-router/`) and 8-profile multiplexing (`gateway.profile_routes`) are live in production. Live cross-department LLM tool execution through `HandoffBroker` (`router/handoff.py`) and interactive WhatsApp onboarding triggers (`router/onboarding.py`) remain decoupled behind unit-tested Python interfaces pending owner-approved cross-group dispatch policies.
2. **Single-Host Resource & Shell Sandboxing Ceiling:** Live execution runs on a single `1.9 GiB RAM` VPS with `terminal.backend: local` (`~718 MB` RAM available, `85%` disk used) and JSON-backed handoff acknowledgements. Future scaling targets containerized shell isolation (`terminal.backend: docker` with dropped Linux capabilities), SQLite-backed `HandoffBroker` locks, and per-department SQLite FTS5 databases.
3. **Channel Adapter Trade-Off:** Baileys `7.0.1` provides zero-fee personal WhatsApp support but relies on an unofficial WebSocket protocol. Commercial multi-tenant deployments should swap this transport for official Slack Bolt, Microsoft Teams, or Meta WhatsApp Cloud APIs.
4. **Known Minor Runtime Technical Debt (Tracked Honestly):**
   - `scripts/health_check.py` still contains legacy default chat/LID fallback constants that should be moved strictly to environment variables in a future code-hygiene PR.
   - One expired external OAuth provider (`nous`, `invalid_grant`) requires manual interactive re-login if needed; `scripts/sync_free_models.py` already automatically reroutes affected aliases (`q4`, `solar`) away from broken providers.
   - One harmless legacy `bot_2` key remains in runtime `sessions.json` (while `state.db` `gateway_routing` is clean).
   - Unattended Google OAuth apps in Testing mode expire refresh tokens every 7 days, requiring re-authorization or verified production OAuth credentials.
5. **Planned Deterministic Cold-Archive Tiering (`C-02`):** Following the Dec 16 `3.55 GiB -> 206.51 MB` SQLite recovery (`retention_days: 60`, `auto_prune: false`), planned zero-LLM-cost (`no_agent: true`) tiering will stage daily compressed `.jsonl.gz` snapshots, upload periodically to Google Drive with strict `md5Checksum` Verify-Before-Prune checks, and expose historical search via an on-demand `session-cold-archive` skill.
6. **Planned Context Database Upgrade (`volcengine/OpenViking` - Architecture Roadmap, Not Yet Active as a Live Daemon on `1.9 GiB` VPS):**
   - **`viking://` Virtual Filesystem Context Model:** Organizes resources, skills, and per-department memory under hierarchical URIs (`viking://resources/`, `viking://agent/skills/`, `viking://user/{dept_id}/memories/`).
   - **3-Tier Progressive Context Loading (`L0 -> L1 -> L2`):** Loads compact `L0` abstracts (`~100` tokens) first, expands to `L1` structural overviews (`~2,000` tokens) when relevant, and loads full `L2` payloads on demand (targeting `83-96%` token reduction over flat injection).
   - **Directory-Scoped Recursive Retrieval:** Maps directly onto the 8 department namespaces to enforce directory-level isolation during semantic lookup.
   - **Automatic Session-to-Memory Compilation:** Extracts durable operational decisions from completed sessions without bloating active `state.db` tables.

---

## Repository Documentation Map

| Category | Document | Audience & Scope |
| :--- | :--- | :--- |
| **Governance & Constitution** | [`AGENTS.md`](AGENTS.md) | Operator constitution (v4), single-SSOT Git boundaries, evidence labels, nightly hygiene protocol |
| **Multi-Agent Architecture** | [`docs/architecture/multi-agent-department-router-adr.md`](docs/architecture/multi-agent-department-router-adr.md) | Live 8-department routing ADR (`DEC-001` to `DEC-010`), fail-closed plugin, onboarding & handoff invariants |
| **Operations Runbook** | [`RUNBOOK.md`](RUNBOOK.md) | Live Ubuntu VPS (`v1.0.7`) service management, Caddy/Webapp, backups, SQLite recovery, troubleshooting |
| **Developer & Git Workflow** | [`docs/git_workflow.md`](docs/git_workflow.md) | Onboarding, `/xcute` 5-phase TDD flow, 5 local guards, PR CI release gates, nightly cron collision fence |
| **Upstream Overlay Patches** | [`patches/upstream-hermes/README.md`](patches/upstream-hermes/README.md) | Active `v1.0.7` 4-patch series (`hermes-v107-runtime-lock.json`) and historical `v0.17.0` / `v0.21.0` lineage |
| **Monitoring & Rollback** | [`docs/monitor-stack.md`](docs/monitor-stack.md) | `health_check.py`, `drift_check.sh`, `sync_free_models.py`, nightly crons, and [`docs/rollback-restore.md`](docs/rollback-restore.md) |
| **Web & Tool Integrations** | [`integrations/README.md`](integrations/README.md) | `hybrid-web`, `search-cascade`, `Agent Reach 1.6.2`, `Crawl4AI`, `MarkItDown`, `Browser-Use`, and MCP servers |
| **Wearable Telemetry Subsystem** | [`huawei-health-sync/README.md`](huawei-health-sync/README.md) | Reverse-engineered Asia DRA cloud client, indoor workout reconstructor, energy math, and cron contract |
| **Operations Ledger & Sync** | [`operations/README.md`](operations/README.md) | Cross-channel coordination ledger policy and [`sync/SYNC-MECHANISM.md`](sync/SYNC-MECHANISM.md) |
| **Historical Lineage & Archives** | [`DECISIONS.md`](DECISIONS.md), [`PROGRESS.md`](PROGRESS.md), [`PRD.md`](PRD.md) | Chronological June-August 2026 WSL2/VPS migration logs and [`docs/archive/2026-11-legacy-briefs/ARCHIVE_MANIFEST.md`](docs/archive/2026-11-legacy-briefs/ARCHIVE_MANIFEST.md) |

---

## License & Attribution

Released under the [MIT License](LICENSE). Built on top of the open-source **Nous Research Hermes Agent** runtime (`v1.0.7`, MIT).
