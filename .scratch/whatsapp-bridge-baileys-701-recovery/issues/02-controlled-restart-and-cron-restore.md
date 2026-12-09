# Ticket 02: Controlled Restart Gate, Cron Restoration & Temp Cleanup

- Status: COMPLETED (2026-12-04 01:17 MYT)
- Blocked by: 01-baileys-701-and-qr-pairing

## Verification Evidence
- Controlled `systemctl --user restart hermes-gateway.service` at `00:46:41 MYT` after 120s settle: clean `SIGTERM` close, reconnected `HTTP 200`, zero `401` errors.
- Confirmed `uptime: 1809s` (~30m) at `01:17 MYT` with `scriptHash: e3b3f32b66f51a09`.
- `jobs.json` backed up (`jobs.json.bak-20261204-011702`) and `c97c00f2fb46` restored to WhatsApp group via official `hermes cron edit`.
- `/tmp/run_a2.sh` and stale `/tmp/wa_pair*` removed (`0` leftover).
- `health_check.py` exited `0`; `health_state.json` clean (`consecutive_fails: 0`, `failed_components: []`).
