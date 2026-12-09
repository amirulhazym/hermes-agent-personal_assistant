# Implementation Plan: WhatsApp Bridge Baileys 7.0.1 & QR Recovery

**Date:** 2026-12-04
**Pipeline:** `/xcute` (Phases A0-A3 live recovery + Phase 5 SSOT closure after 24h soak)
**Spec:** `.scratch/whatsapp-bridge-baileys-701-recovery/spec.md`

## Tasks
1. **Fasa A0 (Completed):** Read-only VPS audit + isolated `/tmp/wa-baileys-sandbox` upgrade test (`7.0.0-rc13` -> `7.0.1`, `22/22` tests green).
2. **Fasa A1 (Completed):** Backup `package.json`/`package-lock.json`, install `@whiskeysockets/baileys@7.0.1` live (`22/22` green), archive corrupt session, complete official `bridge.js --pair-only` QR pairing (device `:7`, `pairingCode: None`).
3. **Fasa A2 (Completed):** Start `hermes-gateway.service`, wait 120s, execute 1 controlled restart (`00:46:41 MYT`), verify clean `SIGTERM` close, `HTTP 200 connected`, zero `401`, and green `health_check.py`.
4. **Fasa A3 (Completed):** Backup `jobs.json`, restore `c97c00f2fb46` delivery to WhatsApp group via `hermes cron edit`, remove `/tmp/run_a2.sh` and stale `/tmp/wa_pair*`, confirm `health_state.json` clean (`consecutive_fails: 0`) at ~30m uptime.
5. **Phase 5 SSOT Closure (Locked & Gate-Verified 2026-12-06; PR Publication Awaiting Owner Push Gate):** 24h soak exceeded at 58.4h continuous uptime (`210,151s` by `2026-12-06 11:09 MYT`), surviving 1 natural `503` (`2026-12-04 09:50:52 MYT`) and 7 `428` reconnects with `0` `401`/`405` revocations. Added overlays #11 (`2026-12-02_whatsapp-bridge-reconnect-single-flight-and-version-pin.patch`, sha256 `09352931b172...`) and #12 (`2026-12-04_whatsapp-bridge-baileys-701.patch`, sha256 `4fdf9af63ad0...`) to `hermes-runtime-source-lock.json`, regenerated `hermes-runtime-tree-manifest.json` (`0` live drift across all `scripts/whatsapp-bridge/` files), updated deploy manifests and reconstruction tests, and verified Phase 5 gates.
