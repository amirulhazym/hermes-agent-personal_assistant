# Spec: WhatsApp Bridge Baileys 7.0.1 Upgrade & Official QR Recovery

## Problem Statement
Between 2026-12-01 and 2026-12-02, newly phone-code-paired WhatsApp sessions (:4, :5, :6) suffered repeated `401 conflict: device_removed` revocations within 2-4 hours on first reconnect or gateway restart, whereas the prior QR-paired session (:3) survived 5 months (2026-07-01 to 2026-12-01). In addition, `@whiskeysockets/baileys` was still pinned to pre-release `7.0.0-rc13` (2026-05-21), and an aborted supervisor run left a half-initialized `creds.json` (`registered: False`).

## Solution
1. Upgrade live `@whiskeysockets/baileys` from `7.0.0-rc13` to stable `7.0.1` (2026-12-03) after isolated sandbox validation (`22/22` unit tests green).
2. Re-pair cleanly using official `bridge.js --pair-only` QR flow (producing `pairingCode: None`, matching the 5-month `:3` baseline) on top of the hardened `bridge.js` (`e3b3f32b`, single-flight reconnect, socket teardown, generation guard, pinned WA Web version).
3. Validate with one controlled `hermes-gateway.service` restart after a 120s initial-sync settle window before restoring `c97c00f2fb46` delivery to the WhatsApp group.
4. Keep a 24-hour soak gate before declaring full stability or opening Phase 5 SSOT PR closure.

## User Stories
1. As the Hermes owner, I want WhatsApp to survive gateway restarts and transient `503` reconnects without `401 conflict: device_removed`, so that scheduled health and medication reminders deliver reliably.
2. As the Hermes owner, I want a verified rollback path and strict `/xcute` documentation for the Baileys `7.0.1` upgrade and cron restoration, so runtime changes remain auditable and reproducible.

## Implementation Decisions
- Live bridge path: `~/.hermes/hermes-agent/scripts/whatsapp-bridge` (`bridge.js` SHA-256 `e3b3f32b66f51a09...`, `bridge_helpers.js` `87567210d5475538...`).
- Package backup: `~/.hermes/backups/whatsapp-bridge-pre-7.0.1-20261204/` and `~/.hermes/backups/whatsapp-bridge-pkg-20261204-003753/`.
- Revoked/corrupt session archived under `~/.hermes/whatsapp/session-archive/`.
- Cron backup: `~/.hermes/backups/jobs.json.bak-20261204-011702`; `c97c00f2fb46` updated via `hermes_cli.main cron edit`.
- Temp scripts (`/tmp/run_a2.sh`, `/tmp/wa_pair_*`) cleaned after verification.

## Testing Decisions
- Sandbox and live unit tests: `node --check bridge.js` + `node --test *.test.mjs` (`22/22` pass, `0` fail).
- Live restart gate (Phase A2): `systemctl --user restart hermes-gateway.service` after 120s sync; verified `HTTP 200 connected`, clean `SIGTERM` socket close, zero `401` errors, `health_check.py` exit `0` (`consecutive_fails: 0`).
- Pending soak gate: 24h continuous uptime + survival of at least one natural `503` reconnect.

## Out of Scope
- Migrating critical alerts permanently to Telegram.
- Pushing SSOT PR to protected `main` before the 24-hour soak passes and owner approves Phase 5.
