<div align="center">

<h1>Hermes</h1>

<h3>AI Agent Harness &amp; Multi-Channel Operations System</h3>

<p>
  <strong>24/7 production-hardened extension of Nous Research Hermes (<code>v1.0.7</code> · Python <code>3.14.9</code>)</strong><br/>
  Fail-closed 8-department WhatsApp multiplexing, deterministic safety hooks, automated CI/manifest release governance, and self-monitoring operations on a single <code>1.9 GiB RAM</code> Ubuntu VPS.
</p>

<p>
  <a href="https://github.com/NousResearch/hermes-agent"><img src="https://img.shields.io/badge/Hermes%20Runtime-v1.0.7%20(Python%203.14.9)-356AC3?style=for-the-badge" alt="Hermes Runtime v1.0.7"/></a>
  <a href="#-live-multi-agent-department-router"><img src="https://img.shields.io/badge/Multi--Agent-8%20Isolated%20Profiles-6F42C1?style=for-the-badge" alt="8 Isolated Profiles"/></a>
  <a href="https://github.com/amirulhazym/hermes-agent-personal_assistant/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/amirulhazym/hermes-agent-personal_assistant/ci.yml?branch=main&style=for-the-badge&label=CI%20(test%20%2B%20pytest%20%2B%20guards)" alt="CI Status"/></a>
  <a href="#-measured-benchmarks--visual-proof"><img src="https://img.shields.io/badge/Memory-SQLite%20FTS5-003B57?style=for-the-badge&logo=sqlite&logoColor=white" alt="SQLite FTS5"/></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-2EA043?style=for-the-badge" alt="MIT License"/></a>
</p>

<p>
  <a href="#-overview--problem-statement">Overview</a> &middot;
  <a href="#-what-i-engineered-vs-upstream-runtime">Ownership</a> &middot;
  <a href="#-architecture--data-flow">Architecture</a> &middot;
  <a href="#-live-multi-agent-department-router">Multi-Agent</a> &middot;
  <a href="#-workflows--governance-pipeline">Workflows</a> &middot;
  <a href="#-measured-benchmarks--visual-proof">Benchmarks &amp; Proof</a> &middot;
  <a href="#-clone--verify-in-30-seconds">Quick Verify</a> &middot;
  <a href="#-security-deployment--cost">Security &amp; Cost</a> &middot;
  <a href="#-repository-documentation-map">Docs Map</a>
</p>

<br/>

<a href="docs/assets/hermes-harness-architecture.png">
  <img src="docs/assets/hermes-harness-architecture.png" alt="Hermes Multi-Channel Agent Harness & Operations Architecture" width="100%"/>
</a>

<br/>
<sub><em>End-to-end live v1.0.7 architecture running 4 platforms, 8 isolated profiles, and 3-job CI governance on 1.9 GiB RAM. Click image for full 3200&times;1800 view.</em></sub>

</div>

<br/>

### At-a-Glance Verified System Footprint

| Runtime & Channels | Multi-Agent & Extensions | Testing & Governance Gates | Live Storage & Headroom |
| :--- | :--- | :--- | :--- |
| **Upstream Base:** [`v1.0.7`](docs/reconciliation/hermes-v107-runtime-lock.json) (`Python 3.14.9`) | **Isolated Profiles:** [`8` live departments](config/profiles/) | **CI Matrix:** [3 parallel jobs](.github/workflows/ci.yml) (`test`, `pytest`, `guards`) | **SQLite FTS5:** `234 MB` 60-day clean store (`341` sessions) |
| **Overlays:** [`4` SHA-256 patches](patches/upstream-hermes/README.md) | **Plugins:** `10` tracked custom plugins | **Deterministic Tests:** `105` CI + `22` parser `unittest` + `pytest` | **Historical Recovery:** `3.55 GiB` &rarr; `206.51 MB` (`-94.3%`) |
| **Live Surfaces:** WhatsApp (`:3000`), Telegram, Webapp (`:9120`), Mobile (`:29800`), CLI | **Skills & Jobs:** `112` skill definitions (`29` project-specific) &middot; `13` active scheduled jobs | **Integrity:** [`695/695` SHA-256 manifest](docs/reconciliation/v3-source-coverage-manifest.json) &middot; [`drift=0`](scripts/monitor/drift_check.sh) | **VPS Budget:** `~$0.84/mo` &middot; `718 MiB` RAM available on `1.9 GiB` |

---

## 🧭 Overview & Problem Statement

Running an AI assistant as a local chat demo is straightforward. Operating one reliably 24/7 inside everyday messaging platforms, where missed alerts, cross-chat leakage, silent OAuth expiry, runaway database growth, or unreviewed shell commands carry real failure costs, requires **harness engineering** rather than prompt tweaking.

| Operational Problem | Engineered Harness Solution | Primary Code & Proof Surface |
| :--- | :--- | :--- |
| **Channel Sprawl & API Fees** | Unifies WhatsApp (local loopback Baileys `7.0.1` on `127.0.0.1:3000`, `$0` Meta API fees), Telegram, Webapp (`:9120` behind Caddy `:29800`), Mobile App, and CLI over shared memory. | [`patches/upstream-hermes/README.md`](patches/upstream-hermes/README.md) &middot; [`RUNBOOK.md`](RUNBOOK.md) |
| **Multi-Agent RAM Explosion** | Routes 8 specialist workspaces over one bot account via native `v1.0.7` profile multiplexing (`DEC-008`) gated by a fail-closed `pre_gateway_dispatch` plugin instead of 8 separate daemons. | [`plugins/department-router/`](plugins/department-router/) &middot; [`scripts/sync_department_profiles.py`](scripts/sync_department_profiles.py) |
| **LLM Guesswork on Critical State** | Moves multi-timestamp parsing, scheduled reminders, wearable energy math, and backups into deterministic, unit-tested Python hooks and `no_agent: true` scripts with atomic writes. | [`hooks/med-auto-confirm/handler.py`](hooks/med-auto-confirm/handler.py) &middot; [`huawei-health-sync/README.md`](huawei-health-sync/README.md) |
| **Live-Server Drift & Unsafe Edits** | Enforces one SSOT repo ([`AGENTS.md`](AGENTS.md) v4), a `695`-entry SHA-256 manifest, 3-job GitHub CI, exact-SHA release promotion, and nightly hygiene/autofix/watchdog crons. | [`AGENTS.md`](AGENTS.md) &middot; [`scripts/nightly_git_hygiene.py`](scripts/nightly_git_hygiene.py) |

### Intended Users & Practical Value

| Operator / Reviewer Persona | Concrete Workflow | Safeguard & Measurable Value |
| :--- | :--- | :--- |
| **Daily Multi-Channel Operator** | Chat seamlessly across WhatsApp, Telegram, Webapp, and Mobile with searchable cross-channel memory | `MEMORY.md` + `USER.md` + SQLite FTS5 (`session_search`) + `4h` idle / `4 AM` daily reset |
| **Department Specialist Workspaces** | Separate groups for ops (`@system`), dev (`@dev`), R&D (`@rnd`), design (`@designer`), finance (`@account`), research (`@researcher`), and strictly isolated `@health` | Deny-by-default ingress; unknown/sandbox groups dropped with 10-char SHA-256 `chat_fp` only |
| **24/7 Automation Reliability Workload** | Scheduled reminders, wearable cloud telemetry (`09:30 / 15:00 / 23:50 MYT`), and daily reporting | `11` of `13` active jobs run `no_agent: true` (`$0` token spend) with `.bak1/.bak2/.bak3` rotation |
| **Hiring Manager / Senior Engineer** | Clone repo on a clean machine with zero keys and verify tests, guards, and architecture | Clean-clone `pytest tests -q`, `127` `unittest` cases, secret/PII scans, and `695/695` manifest check in `< 30s` |

---

## 🛠️ What I Engineered vs. Upstream Runtime

> This repository extends, patches, hardens, and operates the open-source **[Nous Research Hermes Agent](https://github.com/NousResearch/hermes-agent)** (`v1.0.7`, MIT) rather than claiming to have written the base LLM loop from scratch.

| Layer | Owned by Upstream (`NousResearch/hermes-agent v1.0.7`) | Engineered, Patched & Operated Here (`hermes-agent-personal_assistant`) | Key Code Links |
| :--- | :--- | :--- | :--- |
| **Core Runtime & Patches** | Python `3.14.9` CLI/gateway daemon, base SQLite schema, Webapp (`dist-webapp`), base Baileys bridge | `4` minimal SHA-256-pinned `v1.0.7` overlays (retired `8/13` legacy `v0.21.0` patches): fail-closed auxiliary middleware, goal resume reset, Baileys `7.0.1` pin, and on-disk `wa-version.json` reconnect hardening | [`hermes-v107-runtime-lock.json`](docs/reconciliation/hermes-v107-runtime-lock.json)<br/>[`patches/upstream-hermes/`](patches/upstream-hermes/README.md) |
| **Multi-Agent Routing** | Native `gateway.multiplex_profiles`, `profile_routes`, and `pre_gateway_dispatch` hook interface | Fail-closed group registry, Pydantic v2 handoff broker, 4-step self-onboarding state machine, `department-router` plugin, `8` specialist `SOUL.md` personas, and idempotent profile provisioner (`28`-cmd allowlist, `external_dirs`, `4h` reset, `mtime_ns` health bridge) | [`router/`](router/) &middot; [`plugins/department-router/`](plugins/department-router/)<br/>[`sync_department_profiles.py`](scripts/sync_department_profiles.py) |
| **Plugins, Hooks & Research** | Plugin loader interface, hook event bus, bundled default skills | `10` tracked custom plugins (`department-router`, `gemini-r6b3-guardrail`, `git-workflow-guard`, `google-workspace-commands`, `hybrid-web`, `lightclawbot`, `model-providers`, `nightly-git-closure`, `search-cascade`, `trafilatura`), clause-bound `med-auto-confirm` parser, `29` custom skills, `11`-key Tavily + DDGS cascade, `Agent Reach 1.6.2` (`uv`), and `context7` MCP | [`plugins/`](plugins/) &middot; [`hooks/med-auto-confirm/`](hooks/med-auto-confirm/handler.py)<br/>[`integrations/README.md`](integrations/README.md) |
| **Ops, Telemetry & Cost** | None (upstream ships framework unit tests only) | Bearer-authenticated `health_check.py` (RAM + swap tracking, 6h dedup, Telegram HTML escape, Py `3.14` venv discovery), daily `05:15 MYT` `sync_free_models.py` (`75` live models, `11` aliases), stdlib-only `huawei-health-sync`, and `3.55 GiB` &rarr; `206.51 MB` SQLite recovery | [`scripts/health_check.py`](scripts/health_check.py)<br/>[`scripts/sync_free_models.py`](scripts/sync_free_models.py)<br/>[`huawei-health-sync/`](huawei-health-sync/README.md) |
| **Governance & CI** | None | `AGENTS.md` v4 constitution, `/xcute` 5-phase TDD pipeline, 3-job GitHub Actions CI, `secret-scan.sh`, `pii-review.py`, `695`-entry SHA-256 manifest, `drift_check.sh`, and nightly `23:55 / 00:25 / 01:55 MYT` hygiene loop | [`AGENTS.md`](AGENTS.md) &middot; [`.github/workflows/ci.yml`](.github/workflows/ci.yml)<br/>[`scripts/guard/`](scripts/guard/) |

---

## 🏗️ Architecture & Data Flow

### Runtime Request Lifecycle

| Step | Stage | Exact Runtime Behavior | Implementation |
| :---: | :--- | :--- | :--- |
| **1** | **Ingress & Auth** | Messages arrive via loopback Baileys (`127.0.0.1:3000`, authenticated by `.bridge-token`), Telegram long polling, Caddy HTTPS Webapp (`:29800 -> :9120`), or scheduled cron triggers. | [`RUNBOOK.md`](RUNBOOK.md) |
| **2** | **Fail-Closed Admission** | `pre_gateway_dispatch` checks WhatsApp group events against `mtime`-cached `~/.hermes/secrets/departments.local.yaml` (`chmod 600`, outside Git). Unknown/sandbox groups are dropped with a 10-char SHA-256 fingerprint only. | [`plugins/department-router/__init__.py`](plugins/department-router/__init__.py) |
| **3** | **Profile Hydration** | Allowed groups route via native `v1.0.7` `gateway.profile_routes` into `~/.hermes/profiles/<dept>/` with isolated `SOUL.md`, `28`-cmd allowlist, `skills.external_dirs`, and `4h` idle / `4 AM` session reset. | [`scripts/sync_department_profiles.py`](scripts/sync_department_profiles.py) |
| **4** | **Deterministic Hooks** | Before LLM reasoning, lifecycle hooks (e.g., `med-auto-confirm` bridged via `health-default-bridge` with `st_mtime_ns` hot-reload) parse structured clauses and execute atomic state writes. | [`hooks/med-auto-confirm/handler.py`](hooks/med-auto-confirm/handler.py) |
| **5** | **Inference & Persistence** | Requests route across synced provider aliases (`sync_free_models.py`), tool calls obey `300s` HITL approval gates and SSRF guards, and transcripts persist to SQLite WAL/FTS5 (`state.db`). | [`scripts/sync_free_models.py`](scripts/sync_free_models.py) |

<details>
<summary><strong>📐 Expand Interactive Mermaid Diagram &amp; Editable Architecture Sources</strong></summary>

<br/>

Editable diagram sources tracked in this repository:
- Full system flowchart: [`docs/architecture/diagrams/hermes-system-architecture.mmd`](docs/architecture/diagrams/hermes-system-architecture.mmd)
- Multi-agent admission sequence: [`docs/architecture/diagrams/hermes-multi-agent-routing.mmd`](docs/architecture/diagrams/hermes-multi-agent-routing.mmd)
- Archify layout specification: [`docs/architecture/diagrams/hermes-architecture.archify.yaml`](docs/architecture/diagrams/hermes-architecture.archify.yaml)

```mermaid
flowchart TB
    subgraph Ingress["1. Multi-Channel Ingress"]
        WA["WhatsApp Groups & DM<br/>Baileys 7.0.1 Loopback (Port 3000)"]
        TG["Telegram Bot API<br/>Admin & Alerts"]
        WEB["Hermes Webapp (Port 9120)<br/>Caddy HTTPS (Port 29800) & Mobile App"]
        CRON["Cron Scheduler & CLI<br/>13 Active Jobs (11 no_agent)"]
    end

    subgraph Admission["2. Fail-Closed Admission & v1.0.7 Multiplexer"]
        DR["plugins/department-router<br/>pre_gateway_dispatch Hook"]
        DROP["Fail-Closed Skip<br/>Unknown, Sandbox, Onboarding<br/>10-char SHA-256 Fingerprint Only"]
        MUX["gateway.profile_routes (v1.0.7)<br/>8 Isolated Specialist Profiles<br/>28-Cmd Allowlist, 4h Idle / 4 AM Reset"]
    end

    subgraph Runtime["3. Agent Core, Hooks & Tooling (Python 3.14.9)"]
        HOOKS["Deterministic Hooks<br/>med-auto-confirm (clause-bound)<br/>health-default-bridge (mtime_ns)"]
        SKILLS["112 Skills (29 Custom)<br/>skills.external_dirs (/xcute, /med-tracker, /diet-tracker)"]
        SEARCH["Research & Extraction Stack<br/>search-cascade (11-key Tavily + DDGS)<br/>hybrid-web (Trafilatura, Crawl4AI, Jina)<br/>Agent Reach 1.6.2 (uv) & context7 MCP"]
        MODELS["Multi-Provider LLM Router<br/>Codex OAuth, DeepSeek, GMI, Free Tiers<br/>sync_free_models.py (05:15 MYT)"]
    end

    subgraph State["4. Persistence & Secret Boundary"]
        SQLITE["SQLite WAL + FTS5 (state.db)<br/>60-Day Window (234 MB)<br/>341 Sessions, 26,913 Messages"]
        MEM["Durable Memory<br/>MEMORY.md, USER.md, Profile SOUL.md"]
        SECRETS["Private Secrets (Outside Git, chmod 600)<br/>~/.hermes/.env, departments.local.yaml<br/>~/secrets/huawei_tokens.json"]
    end

    subgraph Ops["5. Independent Ops, Telemetry & CI Governance"]
        HEALTH["scripts/health_check.py (Linux Cron)<br/>Bearer Auth, RAM+Swap, 6h Dedup"]
        HUAWEI["huawei-health-sync (09:30, 15:00, 23:50 MYT)<br/>Watch Fit 4 Pro to Dynamic BMR/TDEE"]
        GOV["AGENTS.md v4 Governance<br/>3-Job CI, 695-Entry SHA-256 Manifest<br/>drift_check.sh (drift=0), Nightly Hygiene"]
    end

    WA --> DR
    TG --> MUX
    WEB --> MUX
    CRON --> MUX
    DR -->|"Denied"| DROP
    DR -->|"Allowed Active Dept"| MUX
    MUX --> HOOKS
    MUX --> SKILLS
    MUX --> SEARCH
    MUX --> MODELS
    MUX <--> SQLITE
    MUX <--> MEM
    DR -.->|"Read-Only"| SECRETS
    HEALTH -.->|"GET /health & Alert"| WA
    HEALTH -.->|"HTML-Escaped Alert"| TG
    HUAWEI -.->|"Atomic JSON"| MEM
    GOV -.->|"Hash-Checked Deploy"| Admission
```

</details>

---

## 🤖 Live Multi-Agent Department Router

Instead of running 8 memory-hungry daemons on `1.9 GiB RAM`, Hermes implements **Logical On-Demand Department Residency (`DEC-008`)** behind deterministic Python modules ([`router/registry.py`](router/registry.py), [`router/handoff.py`](router/handoff.py), [`router/onboarding.py`](router/onboarding.py)) and [`plugins/department-router/`](plugins/department-router/). Full architecture decision record: **[`docs/architecture/multi-agent-department-router-adr.md`](docs/architecture/multi-agent-department-router-adr.md)**.

<div align="center">
  <a href="docs/assets/hermes-multi-agent-routing.png">
    <img src="docs/assets/hermes-multi-agent-routing.png" alt="Fail-Closed 8-Department WhatsApp Multiplexing & Isolation Architecture" width="100%"/>
  </a>
  <br/>
  <sub><em>Live 8-department multiplexing topology with deny-by-default group admission, zero raw JID logging, and strict @health isolation.</em></sub>
</div>

<br/>

| Department ID | Alias(es) | Isolated Persona | Allowed Targets & Depth | Approval & Isolation Policy | Status |
| :--- | :--- | :--- | :--- | :--- | :---: |
| `core_pm` | `@core`, `@hermes` | [`core-pm/SOUL.md`](config/profiles/core-pm/SOUL.md) | All 7 specialists (`depth <= 2`) | `owner_direct_orchestrator` | **Live** |
| `account_finance` | `@account`, `@finance-agent` | [`account-expert/SOUL.md`](config/profiles/account-expert/SOUL.md) | `hermes_system` (`depth <= 2`) | `owner_confirm_external_write` | **Live** |
| `hermes_system` | `@system`, `@ops` | [`system-expert/SOUL.md`](config/profiles/system-expert/SOUL.md) | `dev_issues` (`depth <= 2`) | `auto_record_owner_approve_prod_change` | **Live** |
| `rnd_ai` | `@rnd` | [`rnd-specialist/SOUL.md`](config/profiles/rnd-specialist/SOUL.md) | `hermes_system`, `dev_issues` (`depth <= 2`) | `owner_confirm_external_write` | **Live** |
| `frontend_designer` | `@designer`, `@frontend` | [`designer-specialist/SOUL.md`](config/profiles/designer-specialist/SOUL.md) | `dev_issues` (`depth <= 2`) | `owner_confirm_external_write` | **Live** |
| **`health_med`** | **`@health`** | [`health-specialist/SOUL.md`](config/profiles/health-specialist/SOUL.md) | **None (`depth = 0`)** | **`strict_isolated_health_no_cross_leak`** | **Live** |
| `dev_issues` | `@dev` | [`dev-specialist/SOUL.md`](config/profiles/dev-specialist/SOUL.md) | `hermes_system` (`depth <= 2`) | `auto_record_owner_approve_prod_change` | **Live** |
| `researcher` | `@researcher` | [`researcher-specialist/SOUL.md`](config/profiles/researcher-specialist/SOUL.md) | `rnd_ai` (`depth <= 1`) | `read_consult_only` | **Live** |
| `ai_random` | *(none)* | `profiles/sandbox` | None (`depth = 0`) | `deny_all` (dropped at `pre_gateway_dispatch`) | **Denied** |
| `onboarding_candidate` | *(none)* | `profiles/onboarding-gate` | None (`depth = 0`) | `onboarding_owner_only` (4-step [`onboarding.py`](router/onboarding.py)) | **CI Tested** |

### Core Security Invariants (`router/` & `plugins/department-router/`)

| Security Invariant | Enforcement Mechanism | Automated Test Proof |
| :--- | :--- | :--- |
| **Deny-by-Default Ingress** | Rejects unknown JIDs, missing config files, unset `${ENV}` placeholders, and any status other than `active` before prompt creation. | [`tests/test_router.py`](tests/test_router.py) &middot; [`tests/plugins/test_department_router_plugin.py`](tests/plugins/test_department_router_plugin.py) |
| **Zero Raw JID Rule** | Pydantic v2 recursive validators block raw group/LID identifiers inside `target_alias`, metadata, and nested payloads; skip logs emit only a 10-char SHA-256 `chat_fp`. | [`router/handoff.py`](router/handoff.py) &middot; [`plugins/department-router/__init__.py`](plugins/department-router/__init__.py) |
| **Strict Health Boundary** | `health_med` locks `allowed_target_departments: []` and `max_handoff_depth: 0`, using a non-invasive `health-default-bridge` hook with `st_mtime_ns` hot-reload. | [`scripts/sync_department_profiles.py`](scripts/sync_department_profiles.py) |
| **Restart-Safe Idempotency & Approval Hold** | Computes a deterministic `sha256` key per handoff, reloads persisted atomic JSON acks across restarts, blocks self-calls/`depth > 2`, and pauses sensitive writes (`prod_change`, `deploy`, `delete`) for owner approval. | [`router/handoff.py`](router/handoff.py) &middot; [`tests/test_router.py`](tests/test_router.py) |

---

## ⚙️ Workflows & Governance Pipeline

<div align="center">
  <a href="docs/assets/hermes-governance-ci-pipeline.png">
    <img src="docs/assets/hermes-governance-ci-pipeline.png" alt="AGENTS.md v4 Single-SSOT Release and Nightly Hygiene Pipeline" width="100%"/>
  </a>
  <br/>
  <sub><em>Source-first /xcute TDD workflow, 5 local guards, 3-job GitHub Actions CI, exact-SHA release promotion, and nightly 23:55 / 00:25 / 01:55 MYT governance loop.</em></sub>
</div>

<br/>

### Representative Real-World Workflows

| Workflow | Trigger & Failure Risk | Deterministic Mechanism | Verified Evidence |
| :--- | :--- | :--- | :--- |
| **A. Fail-Closed Group Dispatch** | Inbound WhatsApp message from an unapproved or public group (`status: sandbox`) risking prompt injection or token burn | `department-router` returns `{"action": "skip"}`, logs `chat_fp` only (`0` LLM tokens); authorized `@system` loads isolated `SOUL.md` + `28`-cmd allowlist + `/xcute` | [`plugins/department-router/__init__.py`](plugins/department-router/__init__.py)<br/>`8/8` live WhatsApp pings |
| **B. Clause-Bound Multi-Clock Parser** | Single message containing multiple timestamps (e.g., meal time + confirmation time like `"makan 1.30pm ... cc jam 3.15pm"`) previously grabbed the wrong clock | `_extract_med_clause_text()` isolates target clause, preserves compact (`jam 610`), bare (`jam 4`), and AM/PM (`jam 3.15pm`) formats, and fails closed (`HOLD`) on ambiguity | [`hooks/med-auto-confirm/handler.py`](hooks/med-auto-confirm/handler.py)<br/>`73/73` CI + `22/22` unit tests |
| **C. Source-First Release & Nightly Loop** | Unmanaged hotfixes on live VPS creating config drift or leaking secrets into public Git | `/xcute` TDD &rarr; 5 local guards &rarr; 3-job CI &rarr; `APPROVE RELEASE <full-sha>` &rarr; hash-checked `deploy_hermes_runtime.py` &rarr; `drift_check.sh` (`drift=0`) + nightly `23:55 / 00:25 / 01:55 MYT` loop | [`AGENTS.md`](AGENTS.md)<br/>[`docs/git_workflow.md`](docs/git_workflow.md) |

---

## 🕰️ Project Evolution, Decisions & Tech Stack

### Milestone Timeline (June - December 2026)

| Date | Milestone | Concrete Engineering Outcome |
| :--- | :--- | :--- |
| **Jun 2026** | Initial WSL2 Prototype | Built dual-channel WhatsApp Baileys + Telegram assistant on Windows 11 WSL2, verified cross-platform shared memory (`MEMORY.md` + `USER.md`) and `$0` DDGS search. |
| **Jul 2026** | Ubuntu 24.04 VPS Migration | Migrated to always-on `1.9 GiB RAM` Singapore VPS (`~$10.08/yr`) under `systemd`, added `hybrid-web`, `11`-key Tavily rotation, and deterministic safety-chain engine ([`scripts/med_chain/`](scripts/med_chain/)). |
| **Aug - Nov 2026** | Single-SSOT Governance & Wearable Sync | Consolidated branch sprawl into one SSOT repo with `695`-entry SHA-256 manifest, nightly hygiene/autofix/watchdog loop, and stdlib-only [`huawei-health-sync/`](huawei-health-sync/README.md). |
| **Early Dec 2026** | Baileys `7.0.1` Soak, Clean-Clone CI & Router v1 | Verified `58.4h` Baileys soak (`0` `401` revocations), achieved clean-clone `pytest` green in CI (`PR #72`, `#76`), and shipped standalone `router/` Slice v1 (`PR #75`, `18/18` security tests). |
| **16 Dec 2026** | SQLite `state.db` Recovery (`C-01`) | Recovered from `3.55 GiB` unbounded DB corruption via MD5-verified Google Drive backup and clean 60-day rebuild (`206.51 MB`, **`94.3%` reduction**, `PRAGMA integrity_check = ok`). |
| **19 Dec 2026** | Upstream `v1.0.7` (`Py 3.14.9`) & Live 8-Dept Multiplexing | Audited `13` legacy patches in staging, retired `8`, rebased `4` overlays (`PR #79`), enabled Webapp `:9120` behind Caddy `:29800` + Mobile App, and wired live 8-profile routing (`PR #80-#82`). |
| **21 Dec 2026** | Post-v1.0.7 Hardening & Portfolio Hygiene (`PR #83`, `#84`) | Shipped clause-bound parser, 8-profile allowlist/`external_dirs`/`4h` reset inheritance, `Agent Reach 1.6.2`, daily `sync_free_models.py`, `drift=0` reconciliation, and full public hygiene sweep. |

### Key Architecture Decisions & Trade-Offs

| Decision | Chosen Approach | Rejected Alternative(s) | Concrete Trade-Off |
| :--- | :--- | :--- | :--- |
| **Multi-Agent Topology (`DEC-008`)** | Single gateway + native `v1.0.7` `profile_routes` + fail-closed plugin | 8 separate Docker/systemd worker daemons | Fits in `1.9 GiB RAM` (`718 MiB` free) with per-profile isolation; shares one host process restart boundary. |
| **WhatsApp Transport** | Local Baileys `7.0.1` loopback (`127.0.0.1:3000`) + disk `wa-version.json` pin | Meta WhatsApp Cloud API / Twilio BSP | `$0` fees and personal group support; carries unofficial protocol risk mitigated by single-flight backoff, pinning, and Telegram alert fallback. |
| **Upstream Customization** | `4` SHA-256-pinned `.patch` overlays on untouched `v1.0.7` | Long-lived Git fork merging upstream commits | Keeps upstream upgrades clean (`8/13` patches cleanly dropped in `v0.21.0 -> v1.0.7`) with zero upstream commit noise in SSOT. |
| **Deterministic vs. LLM Crons** | `11/13` active jobs run `no_agent: true` Python scripts & hooks | LLM prompts on every scheduled tick | `$0` token spend and zero hallucinated timestamps; requires explicit unit tests as natural-language edge cases evolve. |
| **Context Storage Horizon** | SQLite WAL/FTS5 (`60`-day window) + `MEMORY.md` / `USER.md` | Always-on vector DB or OpenViking daemon on `1.9 GiB` VPS | Preserves `718 MiB` RAM headroom and simple backups; defers `volcengine/OpenViking` `L0/L1/L2` tiering until larger host memory is available. |

### Technology Stack

| Layer | Technology / Version | Responsibility |
| :--- | :--- | :--- |
| **Core Agent Runtime** | Nous Research Hermes `v1.0.7` (`Python 3.14.9`) | Gateway event loop, tool dispatch, profile multiplexing, Webapp (`:9120`), Mobile connector |
| **Messaging & TLS Proxy** | Baileys `7.0.1` (`:3000`), `python-telegram-bot 22.8`, Caddy (`:29800`) | WhatsApp group/DM transport, Telegram admin/alerts, authenticated HTTPS termination |
| **Routing & Validation** | Python `3.12+` / `3.14.9`, Pydantic v2, PyYAML | Fail-closed [`registry.py`](router/registry.py), [`handoff.py`](router/handoff.py), [`onboarding.py`](router/onboarding.py) |
| **Memory & Persistence** | SQLite WAL + FTS5 (`state.db`), Markdown buffers, atomic JSON | 60-day searchable transcripts, cross-channel durable memory, crash-safe automation state |
| **Web Research & MCP** | `search-cascade` (11-key Tavily + DDGS), `hybrid-web` (`Trafilatura`/`Crawl4AI`/`Jina`), `Agent Reach 1.6.2` (`uv`), `context7` MCP | Multi-backend failover search, low-RAM web extraction, read-only up-to-date library docs |
| **Model Providers** | Codex OAuth, DeepSeek V4.1, GMI Cloud, free tiers ([`sync_free_models.py`](scripts/sync_free_models.py)) | Daily `05:15 MYT` model discovery, `11` synced aliases across 8 profiles, auto-repair of dead OAuth aliases |
| **CI & Governance** | GitHub Actions, `pytest >= 8.0`, `unittest`, Bash/Python guards, SHA-256 manifest | 3-job CI (`test`, `pytest`, `guards`), secret/PII gating, `695`-entry drift detection |

---

## 📊 Measured Benchmarks & Visual Proof

All numbers below are directly measured on this repository or the live Ubuntu 24.04 VPS (`2026-12-21`), with exact provenance linked:

| Metric / Verification | Measured Result | Scope & Evidence Link |
| :--- | :--- | :--- |
| **SQLite `state.db` Recovery** | `3.55 GiB` &rarr; `206.51 MB` (**`-94.3%`**); live `234 MB` (`341` sessions / `26,913` msgs in 60-day window; `1,983+` pre-rebuild) | Live `PRAGMA integrity_check = ok` + MD5 Drive backup (`2026-12-16`) |
| **Live VPS Footprint** | `718 MiB` RAM free on `1.9 GiB` total (`310 MiB` swap), `6.0 GB` disk free (`85%` used) running 4/4 platforms + 8 profiles + Caddy | Read-only `free -h`, `df -h`, `systemctl --user status` (`2026-12-21`) |
| **Baileys `7.0.1` Soak** | **`58.4 hours`** continuous uptime through natural `503`/`428` reconnects with **`0` `401` revocations** (`22/22` reconnect tests) | [`patches/upstream-hermes/README.md`](patches/upstream-hermes/README.md) (`2026-12-04`) |
| **Huawei Workout Math** | `322.2 kcal` reconstructed vs. `325 kcal` official Huawei Health app (**`0.86%` variance**, 70-min indoor cycle @ `59.0 kg`) | [`huawei-health-sync/README.md`](huawei-health-sync/README.md) (`2026-11-16`) |
| **Daily Free-Model Sync** | **`75` live models discovered** (`gmi: 73`, `deepseek: 2`), **`11` aliases synced** across root + 8 profiles, dead Nous aliases repaired | [`scripts/sync_free_models.py`](scripts/sync_free_models.py) (`05:15 MYT` cron) |
| **SSOT Drift & Manifest** | **`drift=0` PASS** across all managed runtime paths + **`695/695`** SHA-256 source-coverage manifest validation | [`scripts/monitor/drift_check.sh`](scripts/monitor/drift_check.sh) &middot; [`scripts/guard/manifest-validate.sh`](scripts/guard/manifest-validate.sh) |
| **Automated Test Suites** | `32` unit + `73` integration + `22` clause-bound parser (`127` `unittest`) + standalone clean-clone `pytest` (`0` collection errors) + `3/3` CI green | [`.github/workflows/ci.yml`](.github/workflows/ci.yml) |

### Visual Proof Gallery (Sanitized Captures & Live Runtime Telemetry)

<table>
  <tr>
    <td width="50%" align="center">
      <a href="docs/assets/hermes-v107-live-telemetry.png"><img src="docs/assets/hermes-v107-live-telemetry.png" alt="Hermes v1.0.7 Live Runtime Telemetry Snapshot" width="100%"/></a><br/>
      <sub><strong>1. Live v1.0.7 Runtime &amp; Guard Telemetry (Dec 21, 2026)</strong><br/>Read-only VPS probe: Python 3.14.9, 8/8 profiles, 234 MB clean DB, <code>drift=0</code>.</sub>
    </td>
    <td width="50%" align="center">
      <a href="docs/assets/screenshot-ci-actions-green.png"><img src="docs/assets/screenshot-ci-actions-green.png" alt="GitHub Actions 3-Job CI Green" width="100%"/></a><br/>
      <sub><strong>2. GitHub Actions 3-Job CI Matrix (<code>test</code> + <code>pytest</code> + <code>guards</code>)</strong><br/>Automated secret-scan, PII diff screen, 695-file manifest &amp; clean-clone suite.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <a href="docs/assets/screenshot-clean-clone-pytest.png"><img src="docs/assets/screenshot-clean-clone-pytest.png" alt="Clean-Clone Pytest and 5-Guard Verification" width="100%"/></a><br/>
      <sub><strong>3. Clean-Clone Reproducibility &amp; 5-Guard Gate</strong><br/>Zero API keys or VPS access required to run standalone <code>pytest</code> and guards.</sub>
    </td>
    <td width="50%" align="center">
      <a href="docs/assets/screenshot-ops-governance-telemetry.png"><img src="docs/assets/screenshot-ops-governance-telemetry.png" alt="Sanitized Live VPS Operations and Governance Telemetry" width="100%"/></a><br/>
      <sub><strong>4. 24/7 VPS Operations, Cron &amp; Governance Capture</strong><br/>Sanitized operational proof of scheduler discipline, backup rotation, and uptime.</sub>
    </td>
  </tr>
</table>

---

## 🧪 Clone & Verify in 30 Seconds

Any reviewer can clone this repository on a fresh Linux, macOS, or Windows machine (no VPS runtime, private secrets, or API keys required) and run the full standalone test and governance suites:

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

### 3-Job GitHub Actions CI Matrix ([`.github/workflows/ci.yml`](.github/workflows/ci.yml))

| CI Job | Runner | Enforced Checks | Gate Purpose |
| :--- | :--- | :--- | :--- |
| **`test`** | `ubuntu-latest` (`Py 3.12`) | `32` med-chain unit + `73` integration `unittest` + `py_compile` + `bash -n` | Deterministic safety-chain & hook regression gate |
| **`pytest`** | `ubuntu-latest` (`Py 3.12`) | `pip install -r requirements-test.txt && pytest tests -q` | Clean-clone portability across router, onboarding, plugins, scripts, docs & guards |
| **`guards`** | `ubuntu-latest` | `secret-scan.sh --tree`, `pii-review.py --diff`, `manifest_recompute.py`, `manifest-validate.sh` (`695/695`) | Blocks secrets, email/phone PII leaks, and unrecorded manifest drift |

<details>
<summary><strong>🛡️ How Hermetic Test Isolation Prevents Live-System Accidents (<code>tests/conftest.py</code>)</strong></summary>

<br/>

- **Clean-Clone Collection Policy:** `28` upstream `NousResearch/hermes-agent` overlay test paths (`UPSTREAM_FRAMEWORK_TEST_PATHS`) are excluded by default so `pytest tests -q` stays green without an external framework checkout. Opt in with `--include-framework-tests` or `HERMES_INCLUDE_FRAMEWORK_TESTS=1`.
- **Credential & Environment Stripping:** `_hermetic_environment` unsets all credential-shaped env vars (`*_API_KEY`, `*_TOKEN`, `*_SECRET`), isolates `HERMES_HOME` to `tmp_path`, pins `TZ=UTC` / `LANG=C.UTF-8` / `PYTHONHASHSEED=0`, and disables AWS IMDS lookups.
- **Live-System Signal Guard (`_live_system_guard`):** Intercepts `os.kill`, `os.killpg`, `subprocess.*`, `os.system`, and `asyncio.create_subprocess_*` so an unmocked test can never send `SIGTERM` or `systemctl restart` to a live `hermes-gateway.service`.

</details>

---

## 🔒 Security, Deployment & Cost

### 7-Layer Defense-in-Depth Security Model

| Layer | Enforcement Mechanism | Code / Verification Surface |
| :---: | :--- | :--- |
| **1. Admission** | Fail-closed `plugins/department-router/` (`pre_gateway_dispatch`) + platform user allowlists | [`tests/test_router.py`](tests/test_router.py) &middot; [`test_department_router_plugin.py`](tests/plugins/test_department_router_plugin.py) |
| **2. Zero Raw JIDs** | Pydantic v2 recursive validators reject group/LID strings; skip logs emit 10-char SHA-256 `chat_fp` only | [`router/handoff.py`](router/handoff.py) &middot; [`plugins/department-router/__init__.py`](plugins/department-router/__init__.py) |
| **3. Execution** | Inherited `28`-cmd `command_allowlist`, `300s` HITL approval prompts, SSRF RFC 1918/loopback blocks | [`scripts/sync_department_profiles.py`](scripts/sync_department_profiles.py) |
| **4. Secret Boundary** | `.env`, `departments.local.yaml`, and `huawei_tokens.json` live strictly outside Git (`chmod 600`); `SOUL.md` untracked | [`.gitignore`](.gitignore) &middot; [`scripts/guard/secret-scan.sh`](scripts/guard/secret-scan.sh) |
| **5. Pre-Merge CI** | `secret-scan.sh --tree` + `pii-review.py --diff` + `695`-entry SHA-256 manifest validation + README hygiene guard | [`.github/workflows/ci.yml`](.github/workflows/ci.yml) &middot; [`test_readme_front_door.py`](tests/guard/test_readme_front_door.py) |
| **6. Controlled Release** | Exact-SHA human approval (`APPROVE RELEASE <full-sha>`), hash-checked `deploy_hermes_runtime.py`, and dry-run `rollback_restore.sh` | [`AGENTS.md`](AGENTS.md) &middot; [`docs/rollback-restore.md`](docs/rollback-restore.md) |
| **7. Watchdog Auth** | Linux cron `health_check.py` uses per-session `.bridge-token` Bearer auth, RAM+swap thresholds, and HTML-escaped Telegram fallback | [`scripts/health_check.py`](scripts/health_check.py) &middot; [`test_health_check.py`](tests/scripts/test_health_check.py) |

### Live VPS Topology & Transparent Monthly Operating Cost

| Component | Live VPS Path (`Ubuntu 24.04 · Python 3.14.9 · 1.9 GiB RAM`) |
| :--- | :--- |
| **SSOT Repository (Sole Dev Repo)** | `/home/ubuntu/hermes-agent-personal_assistant-work` |
| **Hermes Runtime Home (`$HERMES_HOME`)** | `/home/ubuntu/.hermes` (`config.yaml`, `state.db`, `profiles/`, `cron/`, `backups/`) |
| **Framework Checkout (Deployment-Managed)** | `/home/ubuntu/.hermes/hermes-agent` (`v1.0.7` + `4` pinned overlays; Webapp `:9120` behind Caddy `:29800`) |
| **Private Secrets (Outside Git)** | `~/.hermes/.env`, `~/.hermes/secrets/departments.local.yaml`, `~/secrets/huawei_tokens.json` (`chmod 600`) |

| Cost Category | Service / Configuration | Monthly Spend |
| :--- | :--- | :---: |
| **24/7 Compute** | Ubuntu 24.04 VPS (`2 vCPU / 1.9 GiB RAM / 40 GB SSD`, Singapore) | `~$0.84 / mo` (`~$10.08 / yr`) |
| **Messaging & HTTPS** | Local Baileys `7.0.1` loopback bridge + Telegram Bot API + Caddy HTTPS | `$0.00 / mo` |
| **Deterministic Automation** | `11` of `13` active jobs run `no_agent: true` (health, med chain, Huawei sync, git hygiene, logrotate) | `$0.00 / mo` |
| **Web Research & Extraction** | `11`-key Tavily free pool + DDGS + Trafilatura + Crawl4AI + Jina Reader + Agent Reach `1.6.2` | `$0.00 / mo` |
| **LLM Inference** | Daily synced free/fast tiers ([`sync_free_models.py`](scripts/sync_free_models.py)) + Codex OAuth + DeepSeek V4.1 fallback | `~$0.60 - $3.00 / mo` |

---

## ⚠️ Known Limitations, Technical Debt & Grounded Roadmap

| Category | Current Limitation / Honest Debt | Grounded Next Step |
| :--- | :--- | :--- |
| **Cross-Dept Tool Dispatch** | Inbound admission (`plugins/department-router/`) and 8-profile multiplexing are live; [`HandoffBroker`](router/handoff.py) and [`OnboardingManager`](router/onboarding.py) remain unit-tested seams pending cross-group write policy approval. | Wire `HandoffBroker` tool calls and owner-gated group onboarding once cross-group dispatch policies are finalized. |
| **Host Isolation & Concurrency** | Runs on one `1.9 GiB RAM` VPS with `terminal.backend: local` (`85%` disk used) and JSON-backed handoff acks. | Move to containerized shell isolation (`terminal.backend: docker`), SQLite-backed handoff locks, and per-department SQLite FTS5 DBs. |
| **WhatsApp Adapter** | Baileys `7.0.1` relies on an unofficial WebSocket protocol for `$0` personal group support. | Swap transport adapter to Slack Bolt, Microsoft Teams, or Meta WhatsApp Cloud API for commercial multi-tenant deployments. |
| **Tracked Minor Runtime Debt** | [`scripts/health_check.py`](scripts/health_check.py) still carries legacy fallback ID constants; one external `nous` OAuth provider needs manual re-login (aliases already rerouted); one harmless legacy `bot_2` entry remains in `sessions.json`; Google OAuth Testing tokens expire every 7 days. | Move `health_check.py` fallback IDs strictly to `.env` in a dedicated code-hygiene PR; upgrade Google OAuth to verified production credentials when unattended Drive sync expands. |
| **Cold Archive Tiering (`C-02`)** | Active `state.db` retains 60 days (`auto_prune: false`) following the Dec 16 `3.55 GiB` recovery. | Implement `$0` (`no_agent: true`) `.jsonl.gz` staging + `md5Checksum` Verify-Before-Prune Drive archiving + on-demand `session-cold-archive` skill. |
| **Context DB Roadmap (`OpenViking`)** | `volcengine/OpenViking` is **not** run as a live daemon on the `1.9 GiB` VPS to protect RAM headroom. | Adopt `viking://` virtual FS, 3-tier `L0 -> L1 -> L2` progressive context loading (`83-96%` target token savings), directory-scoped department retrieval, and session-to-memory compilation when host RAM scales. |

---

## 📚 Repository Documentation Map

| Category | Document | Audience & Scope |
| :--- | :--- | :--- |
| **Governance Constitution** | [`AGENTS.md`](AGENTS.md) | Operator constitution (v4), single-SSOT Git boundaries, evidence labels, nightly hygiene protocol |
| **Multi-Agent ADR** | [`docs/architecture/multi-agent-department-router-adr.md`](docs/architecture/multi-agent-department-router-adr.md) | Live 8-department routing ADR (`DEC-001` to `DEC-010`), fail-closed plugin, onboarding & handoff invariants |
| **Operations Runbook** | [`RUNBOOK.md`](RUNBOOK.md) | Live Ubuntu VPS (`v1.0.7`) service management, Caddy/Webapp, backups, SQLite recovery, troubleshooting |
| **Developer & CI Guide** | [`docs/git_workflow.md`](docs/git_workflow.md) | Clean-clone onboarding, `/xcute` 5-phase TDD flow, 5 local guards, PR CI gates, nightly cron fence |
| **Upstream Overlay Patches** | [`patches/upstream-hermes/README.md`](patches/upstream-hermes/README.md) | Active `v1.0.7` 4-patch series ([`hermes-v107-runtime-lock.json`](docs/reconciliation/hermes-v107-runtime-lock.json)) & historical lineage |
| **Monitoring & Rollback** | [`docs/monitor-stack.md`](docs/monitor-stack.md) &middot; [`docs/rollback-restore.md`](docs/rollback-restore.md) | `health_check.py`, `drift_check.sh`, `sync_free_models.py`, nightly crons, and dry-run restore procedures |
| **Integrations & Research** | [`integrations/README.md`](integrations/README.md) | `hybrid-web`, `search-cascade`, `Agent Reach 1.6.2`, `Crawl4AI`, `MarkItDown`, `Browser-Use`, and MCP servers |
| **Wearable Telemetry** | [`huawei-health-sync/README.md`](huawei-health-sync/README.md) | Reverse-engineered Asia DRA cloud client, indoor workout reconstructor, energy math, and cron contract |
| **Operations Ledger & Sync** | [`operations/README.md`](operations/README.md) &middot; [`sync/SYNC-MECHANISM.md`](sync/SYNC-MECHANISM.md) | Cross-channel coordination ledger policy and historical WSL2-era mirror reference |
| **Historical Archives** | [`DECISIONS.md`](DECISIONS.md) &middot; [`PROGRESS.md`](PROGRESS.md) &middot; [`PRD.md`](PRD.md) | Chronological June-August 2026 logs & [`docs/archive/2026-11-legacy-briefs/ARCHIVE_MANIFEST.md`](docs/archive/2026-11-legacy-briefs/ARCHIVE_MANIFEST.md) |

---

<div align="center">

## 📄 License & Attribution

Released under the **[MIT License](LICENSE)**. Built on top of the open-source **[Nous Research Hermes Agent](https://github.com/NousResearch/hermes-agent)** runtime (`v1.0.7`, MIT).

</div>
