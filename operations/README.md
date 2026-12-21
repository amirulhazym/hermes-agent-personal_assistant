# Operations Metadata Policy

`operations/` contains durable schema/examples and sanitized release evidence only.
The mutable cross-channel coordination ledger lives in the runtime and is not
copied wholesale into public Git.

## Authority

`owner instruction > AGENTS.md (v4) > tested release manifest/procedure > ledger`

The ledger coordinates tasks and records observations. It never authorizes a
mutation, release, message, credential privilege change, or deployment. A stale
`active`, `approved`, or `in-progress` value must yield to an explicit owner
`HOLD` / `PAUSE`.

See `ledger.schema.json` and `ledger.example.json`. Runtime values, sessions,
messages, secrets, and medical/account state remain private.

---

# Operation Ledger (Runtime)

`ledger.json` is the **shared cross-channel operation ledger**. Telegram and
WhatsApp sessions check it before starting long-running work and attach
themselves to the active task rather than duplicating an audit or task already
recorded as active or complete.

## Rules

1. Before long-running work: read `ledger.json`; if a task is `active`, attach
   to it instead of starting a new one.
2. On completion: update the task to `complete` with evidence (SHA, report
   path, date).
3. Non-blocking follow-ups are recorded as `pending` with a note.
4. `operations/**` is a **protected** path: changes require
   `APPROVE RELEASE <full-sha>`.

## Current State (`2026-12-21`)

- **Governance Constitution:** [`AGENTS.md`](../AGENTS.md) v4 active across single-SSOT repo (`/home/ubuntu/hermes-agent-personal_assistant-work`).
- **Live Runtime Baseline:** Upstream Hermes `v1.0.7` (Python `3.14.9`) with 4 SHA-256-pinned overlays (`docs/reconciliation/hermes-v107-runtime-lock.json`), 8 isolated multiplexed department profiles, `695/695` SHA-256 source-coverage manifest verified, and `drift_check.sh` PASS (`drift=0`).
- **Nightly Governance Loop:** Automated `23:55 MYT` hygiene audit, `00:25 MYT` bounded autofix, and `01:55 MYT` closure watchdog active.
