# ⚕ Hermes: AI Agent Harness & Multi-Channel Operations System

[![Runtime](https://img.shields.io/badge/Hermes%20Runtime-v1.0.7%20(Python%203.14.9)-356AC3)](https://github.com/NousResearch/hermes-agent)
[![Channels](https://img.shields.io/badge/Channels-WhatsApp%20%7C%20Telegram%20%7C%20Webapp%20%7C%20Mobile%20%7C%20CLI-26A5E4)](#live-vps-layout--active-modules)
[![Memory](https://img.shields.io/badge/Memory-SQLite%20FTS5%20Session%20Store-003B57?logo=sqlite&logoColor=white)](#verified-operational-proof)
[![CI](https://img.shields.io/github/actions/workflow/status/amirulhazym/hermes-agent-personal_assistant/ci.yml?branch=main&label=CI%20(test%20%2B%20pytest%20%2B%20guards))](https://github.com/amirulhazym/hermes-agent-personal_assistant/actions/workflows/ci.yml)
[![Status](https://img.shields.io/badge/Dogfooded%2024%2F7%20Since-June%202026-2EA043)](#executive-engineering-overview)

> **Verified on this repo (Dec 2026):** GitHub Actions CI (`main` green across `test`, `pytest`, and `guards`) · `105` med-chain `unittest` + standalone `pytest` & plugin/script TDD suites · `10` active custom/installed plugins (including fail-closed `department-router`) · `8` live multiplexed department profiles (`core-pm`, `account-expert`, `system-expert`, `rnd-specialist`, `designer-specialist`, `health-specialist`, `dev-specialist`, `researcher-specialist`) · `13` active scheduled jobs · `60`-day clean SQLite FTS5 store · `112` skill definitions (`29` project-specific).

## Executive Engineering Overview

**Hermes** is a 24/7 **AI agent harness and multi-channel operations system** built by extending and hardening the model-agnostic **Nous Research Hermes** runtime (`v1.0.7`, Python `3.14.9`) across **WhatsApp (local Baileys `7.0.1` loopback bridge on `127.0.0.1:3000`, zero paid Meta API), Telegram, Hermes Webapp (`:9120` behind Caddy HTTPS `:29800`), Hermes Mobile App, and CLI** on a constrained `1.9 GiB RAM` Ubuntu VPS.

### Key Engineering Capabilities Demonstrated
- **Multi-Channel Agent Harness & Extensibility (Live):** Unifies conversational messaging (WhatsApp), admin control (Telegram), Webapp/Mobile App (`:9120` via Caddy `:29800`), and CLI execution over `10` modular plugins, lifecycle hooks, `29` project-specific operational skills (`112` total skill definitions), automation scripts (including Bearer-authenticated `v1.0.7` health monitoring in `scripts/health_check.py`), and read-only docs MCP integration (`context7`).
- **Durable Session Memory & Provenance Hardening (Live):** Uses **SQLite FTS5** (`~1,977` sessions / `~191,600+` indexed messages) alongside compact `MEMORY.md` / `USER.md` buffers, with fail-closed `/resume` session ownership verification across Telegram/WhatsApp LID/JID boundaries (zero `NULL` chat-lane rows).
- **Production Reliability & Governance-as-Code (`AGENTS.md` v4, Live):**
  - Deterministic scheduled workflows (`13` active scheduled jobs, `0` paused) with atomic state writes, `.bak1/.bak2/.bak3` backup rotation, and dry-run safety modes.
  - `300s` human-in-the-loop (HITL) approval gates and fail-closed sender/group allowlisting across config surfaces.
  - Automated GitHub Actions CI enforcing 3 parallel gates (`test`: `105` med-chain `unittest` tests, `pytest`: clean-clone standalone `pytest` suite, and `guards`: secret-scan, PII diff screen, and `695/695` SHA-256 source-coverage manifest validation) plus exact-SHA release promotion.
- **Live 8-Department Multi-Agent Router (`DEC-001` to `DEC-010`, Live on `v1.0.7` Multiplex Profiles):** Fail-closed registry ([`router/registry.py`](router/registry.py)), Pydantic v2 handoff broker ([`router/handoff.py`](router/handoff.py)), and 4-step interactive self-onboarding state machine ([`router/onboarding.py`](router/onboarding.py)) wired into live `hermes-gateway.service` via native `v1.0.7` `gateway.profile_routes`, 8 isolated specialist profiles ([`config/profiles/`](config/profiles/)), idempotent provisioning ([`scripts/sync_department_profiles.py`](scripts/sync_department_profiles.py)), and the fail-closed `pre_gateway_dispatch` plugin ([`plugins/department-router/`](plugins/department-router/)). Enforces deny-by-default JID resolution (sandbox/unknown groups dropped with SHA-256 fingerprint logging only), Zero Raw JID alias indirection, and strict `@health` isolation, backed by unit & negative security tests ([`tests/test_router.py`](tests/test_router.py), [`tests/test_onboarding.py`](tests/test_onboarding.py), [`tests/plugins/test_department_router_plugin.py`](tests/plugins/test_department_router_plugin.py)) and [`docs/architecture/multi-agent-department-router-adr.md`](docs/architecture/multi-agent-department-router-adr.md).

> **Why personal/daily automation modules appear below:** Real personal-operations workflows (wearable telemetry sync, scheduled reminders, and daily EOD reporting) serve as a **24/7 dogfooding reliability workload** where missed alerts carry tangible failure cost, forcing atomic writes, deterministic Python scripts, watchdogs, and strict CI release discipline.

---

## Architecture Overview

![Hermes: Multi-Channel Agent Harness & Operations Architecture](docs/assets/hermes-harness-architecture.png)

---

## What I Built vs. Upstream Runtime

To keep engineering ownership transparent, this repository extends and operates the upstream open-source runtime rather than claiming to have written the base LLM loop from scratch:

| Layer | Owned by Upstream (`Nous Research hermes-agent v1.0.7`) | Engineered, Configured & Operated Here (`hermes-agent-personal_assistant`) |
| :--- | :--- | :--- |
| **Core Runtime Loop** | Python CLI/gateway daemon (`hermes_cli.main gateway run`), core LLM provider loop, base SQLite `state.db` schema, upstream Baileys bridge script (`bridge.js`). | 24/7 `systemd` user-service operation on a constrained `1.9 GiB RAM` VPS, env/secret isolation (`~/.hermes/.env`), memory/swap tuning, and active daily operational dogfooding (`1,983+` SQLite FTS5 sessions, `191,600+` messages). |
| **Plugins, Hooks & Skills** | Plugin loader interface, hook event bus, bundled default skills. | `10` custom/installed plugins (`antigravity-provider`, `department-router`, `gemini-r6b3-guardrail`, `git-workflow-guard`, `google-workspace-commands`, `hybrid-web`, `lightclawbot`, `model-providers`, `nightly-git-closure`, `search-cascade`), lifecycle hooks, `29` project-specific skills (of `112` total), Bearer-authenticated `v1.0.7` `health_check.py`, and `13` active scheduled jobs. |
| **Governance & CI Safety Gates** | None (upstream repo only ships its own framework unit tests). | `AGENTS.md` v4 exact-SHA release workflow, 3-job GitHub Actions CI (`test` + clean-clone `pytest` + `guards`), `scripts/guard/secret-scan.sh`, `pii-review.py`, `695`-file SHA-256 source-coverage manifest (`manifest_recompute.py` + `manifest-validate.sh`), and `nightly_git_hygiene.py`. |
| **Multi-Agent Department Router** | Upstream ships `gateway.multiplex_profiles`, `profile_routes`, and `pre_gateway_dispatch` plugin hook surfaces. | Live 8-department routing (`core_pm`, `@account`, `@system`, `@rnd`, `@designer`, isolated `@health`, `@dev`, `@researcher`) wired via `plugins/department-router/`, `config/profiles/*/SOUL.md`, `scripts/sync_department_profiles.py`, `router/registry.py`, `router/handoff.py`, and `router/onboarding.py`, with private `chmod 600` JID registry outside Git and fail-closed sandbox denial. |

---

## Known Limitations & Future Improvements

- **Cross-Department Handoff Broker Live Tool Wiring (Next Slice):** Live inbound admission (`plugins/department-router/` on `pre_gateway_dispatch`) and 8-profile multiplexing (`gateway.profile_routes` + isolated `SOUL.md` personas visible in Hermes Mobile App) are live in production. Live cross-department tool dispatch through `HandoffBroker` (`router/handoff.py`) and interactive group onboarding commands (`router/onboarding.py`) remain decoupled behind unit-tested Python interfaces pending owner-approved cross-group dispatch policies.
- **Channel Transport Tradeoff:** Uses a local loopback Baileys bridge (`127.0.0.1:3000`) for zero-fee personal operations; commercial enterprise deployments should swap this adapter for official Slack Bolt, Microsoft Teams, or Meta WhatsApp Cloud APIs.
- **Single-Host Resource & Isolation Ceiling:** Live runtime operates on a single `1.9 GiB RAM` VPS using the local shell backend (`terminal.backend: local`) with JSON-backed handoff acknowledgements. Planned hardening includes containerized shell sandboxing (`terminal.backend: docker` with dropped Linux capabilities), SQLite-backed `HandoffBroker` concurrency locks, and per-department SQLite FTS5 memory namespaces.
- **SQLite State Growth, Incident Recovery & Deterministic Cold-Archive Tiering (Dec 2026 Operational Lesson):** Unbounded session logs previously grew the live SQLite `state.db` to `3.55 GiB` and triggered database corruption. Recovery reduced live storage to `206.51 MB` (`94.3%` reduction) by capturing an MD5-verified cold backup to Google Drive and rebuilding a clean 60-day active window (`retention_days: 60`, `auto_prune: false`). In parallel, unattended Google OAuth Testing-mode integrations hit the 7-day refresh-token expiry ceiling, requiring re-authorization or verified production credentials. Planned zero-LLM-cost (`no_agent: true`, `$0` token spend) hot/cold archive tiering will stage daily local `.jsonl.gz` snapshots, upload on days `1, 7, 14, 21, 28` to Google Drive with strict `md5Checksum` Verify-Before-Prune validation, and expose historical lookup via an on-demand `session-cold-archive` skill.
- **Planned Context Database Upgrade: OpenViking Integration (`volcengine/OpenViking` - Architecture Roadmap, Not Yet Installed on 1.9 GiB VPS):** As multi-agent department workflows scale beyond flat Markdown files and SQLite FTS5, OpenViking is planned as the next-generation context management layer (pending host RAM headroom or a dedicated sidecar host):
  1. **`viking://` Virtual Filesystem Context Model:** Organizes documents, reusable skills, and per-department memory under a unified hierarchical URI namespace (`viking://resources/`, `viking://agent/skills/`, `viking://user/{dept_id}/memories/`) instead of scattered local files.
  2. **3-Tier Progressive Context Loading (`L0 -> L1 -> L2`):** Loads lightweight `L0` abstracts (`~100` tokens) first, expands to `L1` structural overviews (`~2,000` tokens) only when relevant, and fetches full `L2` payloads on demand (targeting `83-96%` token reduction compared to flat chunk injection).
  3. **Directory-Scoped Recursive Retrieval for Multi-Agent Isolation:** Maps cleanly onto department namespaces (`@account`, `@health`, `@system`, `@rnd`, `@designer`, `@dev`, `@researcher`) by combining directory-level access scoping with semantic retrieval so each agent traverses only its authorized context tree.
  4. **Automatic Session-to-Memory Compilation:** Extracts durable facts and operational decisions from completed conversations into structured long-term memories, complementing deterministic `.jsonl.gz` cold-archive tiering without bloating active `state.db` tables.

---

## Verified Operational Proof

### 1. GitHub Actions CI & Security Gates (`test` + `pytest` + `guards` Green on `main`)
![GitHub Actions CI & Security Gates](docs/assets/screenshot-ci-actions-green.png)

### 2. Clean-Clone Reproducibility & 5-Guard Release Gate
![Clean-Clone Pytest and 5-Guard Verification](docs/assets/screenshot-clean-clone-pytest.png)

### 3. Live 24/7 VPS Operations, Schedule & Governance Telemetry (Sanitized)
![Sanitized Live VPS Operations & Governance Telemetry](docs/assets/screenshot-ops-governance-telemetry.png)

---

## Clone & Verify in 30 Seconds

Any reviewer can clone this repository on a fresh machine (no VPS runtime or API keys required) and verify the standalone test and safety suites cleanly:

```bash
git clone https://github.com/amirulhazym/hermes-agent-personal_assistant.git
cd hermes-agent-personal_assistant

# 1. Standalone pytest suite (0 collection errors, 0 failures)
python3 -m venv .venv
.venv/bin/pip install -r requirements-test.txt
.venv/bin/pytest tests -q

# 2. Deterministic safety-chain unittest gates (32 unit + 73 integration = 105 tests)
python3 -m unittest discover -s scripts/med_chain/tests -p "test_*.py"
python3 -m unittest scripts.test_chain_adapter scripts.test_chain_llm scripts.test_effective_done scripts.test_cc_atomic scripts.test_dexa_dose_dataflow hooks.med-auto-confirm.test_time_parse

# 3. Security & source-coverage manifest guards
bash scripts/guard/secret-scan.sh --tree
bash scripts/guard/manifest-validate.sh docs/reconciliation/v3-source-coverage-manifest.json HEAD
```

> **Collection Policy (`tests/conftest.py`):** The 28 upstream `NousResearch/hermes-agent` overlay tests (`UPSTREAM_FRAMEWORK_TEST_PATHS`) are excluded by default on standalone clones so `pytest tests -q` stays green without requiring an external framework checkout. Pass `--include-framework-tests` (or set `HERMES_INCLUDE_FRAMEWORK_TESTS=1`) when running against a mounted upstream runtime. Live-VPS parity checks automatically enforce on the VPS and skip cleanly off-VPS.

---

## Live VPS Layout & Active Modules

> **Authoritative SSOT Policy (`AGENTS.md` v4):** This public repository is the durable application-source and recovery record (`main` is the sole permanent application-source branch). All promotions to `main` require exact-SHA owner approval (`APPROVE RELEASE <full-sha>`), secret/PII scans, and `v3-source-coverage-manifest.json` hash verification.

| Purpose | Live VPS Path (`Ubuntu · Python 3.14.9 · 1.9 GiB RAM`) |
|---|---|
| Application-source SSOT (this repo) | `/home/ubuntu/hermes-agent-personal_assistant-work` |
| Hermes runtime (`$HERMES_HOME`) | `/home/ubuntu/.hermes` (config, `.env`, runtime state, skills, cron; `SOUL.md` stays untracked) |
| Framework runtime (deployment-managed) | `/home/ubuntu/.hermes/hermes-agent` (`v1.0.7`, Python `3.14.9`, Webapp `:9120` behind Caddy `:29800`; patches locked in `docs/reconciliation/hermes-v107-runtime-lock.json`) |
| Private secrets | `~/secrets/` (`chmod 700` dir, `chmod 600` files, strictly outside Git) |

Active modules with dedicated documentation:

- **[`AGENTS.md`](AGENTS.md)** + **[`skills/operator/xcute/SKILL.md`](skills/operator/xcute/SKILL.md)** — operator constitution (v4), single-SSOT Git lifecycle, nightly hygiene/autofix/watchdog protocol, and 5-phase `/xcute` engineering pipeline.
- **[`plugins/hybrid-web/`](plugins/hybrid-web/)** + **[`plugins/search-cascade/`](plugins/search-cascade/)** + **[`skills/research/agent-reach/`](skills/research/agent-reach/SKILL.md)** — multi-backend web research and extraction stack (Tavily/DDGS cascade, Trafilatura/Crawl4AI, low-RAM Jina Reader fallback, Playwright child-driver leak reaper).
- **[`huawei-health-sync/README.md`](huawei-health-sync/README.md)** + **[`skills/health/huawei-health-cloud-sync/`](skills/health/huawei-health-cloud-sync/)** — wearable telemetry sync pipeline (`09:30 / 15:00 / 23:50 MYT`) with settling-window guards, dynamic weight/BMR calculation, and strict refusal to fabricate missing metrics.
- **[`skills/diet-tracker/`](skills/diet-tracker/)** + **[`scripts/diet_report.py`](scripts/diet_report.py)** — deterministic daily EOD reporting and label-first nutrition verification (24/7 dogfooding reliability workload).
- **[`scripts/guard/`](scripts/guard/)** + **[`scripts/nightly_git_hygiene.py`](scripts/nightly_git_hygiene.py)** — automated secret scanning, PII diff gating, manifest validation (`695` tracked entries), and `23:55 / 00:25 / 01:55 MYT` hygiene + closure watchdog loop.

---

<details>
<summary><strong>📜 Historical Record: Original June–August 2026 WSL2 Setup & Architecture Archive (Click to Expand)</strong></summary>

> *Note: Archived root briefs from the WSL2 era live under [`docs/archive/2026-11-legacy-briefs/`](docs/archive/2026-11-legacy-briefs/ARCHIVE_MANIFEST.md). Everything inside this collapsible section is preserved for historical lineage only; the live production runtime is the Ubuntu VPS (`v1.0.7`, Python `3.14.9`, `13` active scheduled jobs) documented above.*

## 🚀 Getting Started

### 📋 What You Need

| Item | Purpose |
|---|---|
| DeepSeek API key | LLM inference (the only paid component — ~$0.02-0.10/day) |
| WhatsApp phone number | Bot number (dedicated SIM recommended) |
| Telegram account | BotFather access to create the bot |
| Windows 11 PC | Or any always-on Linux host (see VPS migration below) |

### 📁 Where Everything Lives

```
F:\
├── wsl\hermes-agent\          ← WSL2 distro (VHDX, 1.3 GB)
│   └── home\amirul\.hermes\
│       ├── config.yaml         ← All settings (model, cron, tools, memory)
│       ├── .env                ← API keys, tokens (chmod 600)
│       ├── SOUL.md             ← Persona and behavior rules
│       ├── memories\           ← USER.md + MEMORY.md (shared across platforms)
│       ├── cron\\               ← 27+ scheduled jobs (incl. 20 med reminders)
│       ├── whatsapp\session\   ← WhatsApp credentials (chmod 700)
│       └── logs\               ← gateway.log, agent.log, errors.log, watchdog.log
├── obsidian-vault\             ← Knowledge base (PARA structure, plain .md)
├── Obsidian\                   ← Obsidian 1.12.7 portable app
├── hermes\                     ← Startup scripts + status dashboard
│   ├── gateway-start.ps1       ← 3-layer auto-start entry point
│   └── status.ps1              ← One-command monitoring dashboard
└── AI Prep\OVIS\Hermes Agent\MJay\  ← This repo (all docs + config)
```

### 💬 How to Chat with Hermes

| Platform | How | Example |
|---|---|---|
| **Telegram** | DM your bot | `Hello` → Hermes responds |
| **WhatsApp** | Message bot's Hotlink number | `Pagi boss` → Hermes responds |

### ⌨️ Quick Commands (from chat)

| Command | What it does |
|---|---|
| `/model deepseek:deepseek-v4-pro` | Switch to Pro for hard tasks |
| `/model deepseek:deepseek-v4-flash` | Switch back to Flash |
| `/usage` | Show session token usage |
| `/new` | Fresh session (loads updated memory) |
| `/background <task>` | Run long research in background |
| `/cron add "every 2h" "remind me..."` | Create scheduled task |
| `/topic` | Enable multi-session DM mode |
| `/approve` / `/deny` | Approve/deny pending dangerous actions |
| `/skills` | List all available skills |
| `Search latest news about X` | Web search via DDGS |

---

## 🏗️ Architecture

### 🖥️ System Diagram

```
User message (WhatsApp/Telegram)
    │
    ▼
Gateway process (single long-running daemon)
    ├── Platform adapters (Telegram API + WhatsApp Baileys bridge)
    ├── Session store (SQLite, FTS5 indexed)
    ├── Cron scheduler (60s tick, file-locked)
    └── Housekeeping (circuit breakers, health checks)
    │
    ▼
Agent Core
    ├── SOUL.md → system prompt
    ├── USER.md + MEMORY.md → durable context
    ├── Skills system → procedural memory
    └── Tool policy → approval gates, blocklist
    │
    ▼
DeepSeek API (https://api.deepseek.com)
    ├── Default: deepseek-v4-flash ($0.0028/M cache-hit)
    └── Escalation: deepseek-v4-pro ($0.003625/M cache-hit)
```

### 📊 Technology Stack

| Component | Technology | Purpose |
|---|---|---|
| Agent framework | Hermes Agent v0.17.0 (historical WSL2; live VPS is **v1.0.7**) | Core agent with memory, skills, cron, multi-platform |
| LLM | DeepSeek V4 Flash/Pro | Primary inference model |
| Host | WSL2 on Windows 11 + Ubuntu 24.04 LTS | Runtime environment (all data on F: drive) |
| WhatsApp bridge | Baileys v7 (WhiskeySockets) | Unofficial WhatsApp Web protocol client |
| Telegram | python-telegram-bot via official Bot API | Official Telegram integration |
| Web search | DDGS v9.14 (DuckDuckGo) | Free unlimited search backend |
| Memory | MEMORY.md + USER.md + FTS5 SQLite | Cross-platform durable + session search |
| Voice transcription | faster-whisper (base model, local, free) | Speech-to-text for voice notes |
| Knowledge base | Obsidian 1.12.7 portable (F:) + vault (F:) | Second brain with PARA structure, accessible to both Hermes and user |
| Cron | Hermes built-in + Linux crontab | 27+ scheduled jobs + watchdog (incl. 20 med reminders) |
| Monitoring | status.ps1 (PowerShell) + logs + Telegram alerts | Gateway health, disk space, cron status |
| Source control | Git + GitHub public application-source repo | Durable source/recovery record; raw private runtime state stays outside public Git |

### 🔄 Data Flow

1. **User sends message** on WhatsApp or Telegram → platform adapter receives it
2. **Session store** loads conversation context (SQLite FTS5) + **durable memory** (MEMORY.md/USER.md) injected into system prompt
3. **Agent processes** with tool access (web search, memory, cron, terminal)
4. **DeepSeek API** generates response (Flash default, Pro on escalation)
5. **Response delivered** back to same platform, session updated

### 🔒 Security Model (7 Layers)

| Layer | Mechanism | Status |
|---|---|---|
| 1 — User authorization | Platform allowlists (specific IDs only) | ✅ Active |
| 2 — Admin/user split | `allow_admin_from` gates dangerous commands | ✅ Configured |
| 3 — Dangerous command approval | Pattern-based approval prompts | ✅ Active |
| 4 — Secret protection | `.env` chmod 600, session chmod 700, auto-redaction in logs | ✅ Verified |
| 5 — SSRF protection | RFC 1918/loopback/link-local blocked by default | ✅ Active |
| 6 — Context injection scanning | `.env` and prompt injection patterns blocked | ✅ Active |
| 7 — Git safety | `.gitignore` covers all secret paths, commits verified clean | ✅ Verified |

### 🚨 Gateway Resilience (3-Layer Auto-Start)

```
PC power on / Windows login
    │
    ▼
Layer 1: Startup Folder → gateway-start.ps1
    │ (checks WSL2, starts gateway if dead, logs to F:\hermes\gateway-start.log)
    │
Layer 2: Linux crontab → every 5 min
    │ (pgrep check → setsid restart if < 2 processes → logs to watchdog.log + gateway.log)
    │
Layer 3: Daily Health Report → Telegram 09:00
    │ (Hermes checks gateway health, reports platform status, usage)
    │
    ▼
Gateway always recovered within 5 minutes of any failure
```

### 🧠 Same-Brain Memory Architecture

```
WhatsApp session (chat: 13186...@lid)
    │                               │
    ├─ Session transcript (FTS5 SQLite, platform-isolated)
    │                               │
    └─ Durable memory ──────┬──────┘
                            │
                    MEMORY.md + USER.md
                   (2,200 + 1,375 chars)
                 Shared across ALL platforms
                            │
                    ┌───────┴───────┐
                    │               │
            Telegram session    CLI session
          (chat: 679729206)   (any terminal)
```

**How it works:**
- Durable memory (MEMORY.md + USER.md) is **injected into every session's system prompt at start**
- Changes written to disk immediately, visible on **next session reset** (idle 4h or daily 4 AM)
- `session_search` tool finds past conversations from ALL platforms via FTS5 SQLite
- Architecture matches PRD design exactly — confirmed working in cross-platform tests

### 📅 Cron Orchestration

#### System Jobs (7)

| Job | Schedule | To | Purpose |
|---|---|---|---|
| Morning Briefing | 07:00 daily | WhatsApp | Today's commitments + habit nudge |
| Daily Usage Report | 08:00 daily | Telegram | Token usage + cost estimate (RM) |
| Daily Health Report | 09:00 daily | Telegram | Gateway health + platform status |
| Goal Check-in | 20:00 Mon/Wed/Fri | WhatsApp | Habit tracking encouragement |
| Evening Check-in | 21:00 daily | WhatsApp | EOD review + carry-forward |
| Weekly Review | 10:00 Sunday | Telegram | Open loops + weekly priorities |
| Log Rotate | 06:00 Sunday | Local | Logrotate (no-agent, $0 cost) |

#### Medication Reminder System (20 jobs)

| Time | Initial Reminder | +15 min | +30 min | +45 min |
|------|:----------------:|:-------:|:-------:|:-------:|
| **06:00** | Morning medication #1 | ⏰ | ⏰ | ⏰ |
| **08:00** | Morning medication #2 | ⏰ | ⏰ | ⏰ |
| **12:00** | Afternoon medication | ⏰ | ⏰ | ⏰ |
| **16:00** | Late afternoon medication | ⏰ | ⏰ | ⏰ |
| **20:00** | Evening medication | ⏰ | ⏰ | ⏰ |

Each slot: initial reminder + 3 follow-ups every 15 min until confirmed. Single separate messages, never bundled.

**Controls:**
- Quiet hours: 23:00–07:00 MYT (no proactive messages)
- Daily cap: max 3 non-urgent pings
- Stop/later/snooze via "dnd" / "jangan kacau"
- No cron fires during quiet hours

---

## 📖 The Build Journey

### 🎯 Why I Built This

I wanted a personal AI assistant that **lives where I already communicate** — WhatsApp for daily chat, Telegram for admin/review work. Not another app. Not a web dashboard. Something that feels human, remembers me, and proactively helps. Built on the open-source Nous Research Hermes Agent framework, powered by DeepSeek (the only paid component at ~RM2-3/month).

The project connects to my work interest in **enterprise storage and edge AI infrastructure**. Building Hermes was partly about learning how AI agents work end-to-end — from LLM inference to persistent memory to cross-platform messaging to self-healing infrastructure.

### 📈 Phase Timeline (June 2026)

| Phase | What | Key Moment |
|---|---|---|
| **0** — Pre-flight | Verified all docs, DeepSeek pricing, Baileys maintenance | Confirmed everything before touching code |
| **1** — Guardrails | AGENTS.md, opencode.json, .gitignore, git init | Build-time safety first |
| **2** — Install | Hermes v0.17.0 on WSL2, pinned version | Moved WSL2 distro to F: drive to save SSD space |
| **3** — DeepSeek | Configured Flash default, Pro escalation, auxiliary routing | Verified with test query |
| **4** — Telegram | BotFather setup, allowlist admin config | First cross-platform message received |
| **5** — WhatsApp | Baileys QR pairing, dedicated Hotlink SIM | Two platforms, one brain confirmed |
| **6** — Gateway | Systemd attempt → Linux crontab, startup scripts, daily health cron | **Systemd disabled** (WSL2 bug), replaced with reliable crontab watchdog |
| **7** — Persona | SOUL.md (rojak persona), USER.md profile, memory policy | **Same-brain test passed**: taught on WhatsApp, recalled on Telegram |
| **8** — Cron | 7 proactive jobs, quiet hours, caps, scheduling | First evening check-in fired at 21:00 |
| **9** — Web | DDGS (DuckDuckGo) free search, voice transcription | Web search limited by API keys, DDGS resolved it |
| **10** — Harden | Security audit, RUNBOOK.md, monitoring dashboard, VPS migration guide | 5/5 security items passed; no secrets in logs |
|| **11** — Obsidian + Health | Knowledge base vault (PARA), portable app, health tracking system (20 cron reminders) | Zero C: drive — vault + app on F:. 20 health reminders with 15-min escalation. |
|| **12** — Tool Integrations | Crawl4AI, MarkItDown, Browser-Use, curl-impersonate integrated + documented | 4 web/data tools added; Firecrawl removed (license conflict) |
|| **13** — Runner Audit | Sidekick → OpenCode Go migration, audit pipeline, nightly audit cron | 31-page audit uncovered 8 issues; all resolved same day |
|| **14** — Config + Model Audit | Config v31, model overrides, NVIDIA-only limit, Gemini removal | 12-model chain → 5 models; systemd removed; fix-models.sh locked |
|| **15** — Diagnostic Sprint | Health dashboard, script fixes, cron rationalisation, gateway watchdog fix | 8P → 14P disk; 6x faster diagnostics; 2h→15min gdrive scan |
|| **16** — Resolution Plan | npm audit (5 vulns → 1), config v30→v31, delivery verification | 5 delivery failures → 0; Skills Hub fixed |
|| **17** — Integration Docs | Crawl4AI, MarkItDown, Browser-Use setup docs + verification | Everything documented for AI agent reference |
|| **18** — Design Skills + Workflow | 17 skills installed, ai-design-workflow pipeline, portfolio v2 test | Vision critique loop codified as skill; vibe-coding gap identified |

### 🎓 Key Decisions & Lessons Learned

**1. Oracle Cloud vs WSL2 on Owned Hardware**
Oracle Always Free ARM (2 OCPU, 12 GB RAM) was the original target. But Oracle requires a credit card for identity verification — my debit cards were rejected. Moved to WSL2 on my Windows 11 PC. Bonus: zero cloud billing anxiety, zero reclamation risk, and the architecture is identical to a future Linux VPS.

**2. Systemd in WSL2**
Disable systemd in `/etc/wsl.conf` — it causes hangs and unreliable process management. Gateway starts reliably via `setsid` with WSL2's default init.

**3. DDGS vs Brave vs SerpAPI — Why Free Won**
Hermes supports Exa, Firecrawl, Tavily, and other paid web search backends. For a personal assistant, free wins. DDGS (DuckDuckGo Python package) provides unlimited searches with no API key. It's search-only (no URL extraction), but that's fine for 98% of use cases. Brave free tier (2,000/month) was the backup.

**4. Docker Desktop Moved to F: Drive**
Docker Desktop stores WSL2 distros on C: drive by default — consuming precious SSD space. Exported both `docker-desktop` and `docker-desktop-data` to F: drive, freed **4.8 GB** on C:. All WSL2, Docker, and project data now lives on F: exclusively.

**5. Cross-Platform Memory Is Harder Than It Looks**
Hermes uses a "frozen snapshot" pattern — memory loads at session start, not mid-session. Teaching a fact on WhatsApp won't appear on Telegram until the Telegram session resets (idle timeout or `/new`). **Solution**: reduced idle timeout from 24h to 4h, added `session_search` instruction in SOUL.md. Trade-off accepted.

**6. Obsidian — Second Brain for Under RM0, Now With Health Tracking**
Added a plain-file knowledge base accessible to both Hermes and the user. No subscriptions, no cloud, no lock-in. Hermes reads, searches, creates notes directly in the vault via the Obsidian skill. Portable app on F: drive, zero C: impact. PARA structure keeps things organised from day one. The entire setup took under 30 minutes — vault, app, skill, and first notes all live. **Expanded to include health tracking**: 20 daily reminder cron jobs with 15-min escalation, Health.md as source of truth for schedule, verified online before committing.

## 🛠️ Operations & Monitoring

### 📊 One-Command Dashboard

```powershell
powershell -File "F:\hermes\status.ps1"

# Auto-refresh every 60 seconds
powershell -File "F:\hermes\status.ps1" -watch
```

Shows: gateway health, platform connections, cron jobs, watchdog status, disk space, recent logs, quick action commands.

### 🔧 Common Maintenance

| Task | Command |
|---|---|
| Check gateway status | `wsl -d hermes-agent -- ps aux \| grep hermes` |
| Restart gateway | `powershell -File "F:\hermes\gateway-start.ps1"` |
| View live logs | `wsl -d hermes-agent -- tail -f ~/.hermes/logs/gateway.log` |
| Usage insights | `wsl -d hermes-agent -- bash -l -c "hermes insights --days 7"` |
| Cron list | `wsl -d hermes-agent -- bash -l -c "hermes cron list"` |
| WhatsApp re-pair | `wsl -d hermes-agent -- bash -l -c "hermes whatsapp"` |
| Backup config | `wsl -d hermes-agent -- tar czf /mnt/f/backups/hermes-$(date +%Y%m%d).tar.gz ~/.hermes/` |
| C: drive check | PowerShell: `Get-PSDrive C \| Select Free` |

### 📚 Documentation Index

| Document | What It Contains |
|---|---|
| [`PRD.md`](PRD.md) | Product requirements, architecture, implementation plan, risk register |
| [`DECISIONS.md`](DECISIONS.md) | All decisions across phases, verified facts, deviations, open questions |
| [`PROGRESS.md`](PROGRESS.md) | Phase-by-phase progress tracking, what was done, commands run, blockers |
| [`RUNBOOK.md`](RUNBOOK.md) | Operational handover — startup, backup, restore, troubleshooting, key rotation |
| [`ADVANCED-IDEAS.md`](ADVANCED-IDEAS.md) | 10 advanced Hermes use cases (self-improvement, chained cron, voice chains) |
| [`AGENTS.md`](AGENTS.md) | Safety rules for coding agents working on this project |

---

## 📋 Quick Reference

### 📞 Platform Config

| Platform | Purpose |
|---|---|
| WhatsApp | Daily chat via dedicated bot number |
| Telegram | Admin surface via BotFather-created bot |

### 💰 Model Pricing (DeepSeek, per 1M tokens)

| Model | Cache Hit | Cache Miss | Output |
|---|---|---|---|
| Flash | $0.0028 | $0.14 | $0.28 |
| Pro | $0.003625 | $0.435 | $0.87 |

### ⏰ Cron Jobs Summary

| Time | Platform | What |
|---|---|---|
| 06:00-06:45 | WhatsApp | Medication: Morning #1 (4 jobs) |
| 07:00 | WhatsApp | Morning briefing |
| 08:00-08:45 | WhatsApp | Medication: Morning #2 (4 jobs) |
| 08:00 | Telegram | Usage report |
| 09:00 | Telegram | Health report |
| 12:00-12:45 | WhatsApp | Medication: Afternoon (4 jobs) |
| 16:00-16:45 | WhatsApp | Medication: Late afternoon (4 jobs) |
| 20:00 (M/W/F) | WhatsApp | Goal check-in |
| 20:00-20:45 | WhatsApp | Medication: Evening (4 jobs) |
| 21:00 | WhatsApp | Evening check-in |
| Sun 06:00 | Local | Log rotate |
| Sun 10:00 | Telegram | Weekly review |

**Historical WSL2-era total: 27 jobs** *(superseded on live VPS by `13` active scheduled jobs documented above)*

---

*Historical WSL2 archive footer (June 28, 2026) · Current public SSOT repo verified December 2026*

</details>
