# Ticket 03: 24-Hour Soak Verification & Phase 5 SSOT PR Closure

- Status: SSOT LOCKED & GATES VERIFIED (2026-12-06 MYT; awaiting owner push/PR approval)
- Blocked by: 02-controlled-restart-and-cron-restore (COMPLETED)

## Verified Soak Evidence (2026-12-06 11:09 MYT)
- Continuous bridge uptime: `210,151s` (~58.4h since `2026-12-04 00:46:41 MYT`, exceeding 24h target `2026-12-05 00:47 MYT`).
- Natural reconnects survived cleanly: `1` x `503 stream:error` (`2026-12-04 09:50:52 MYT`), `7` x `428` reconnects (latest `2026-12-06 05:46:36 MYT`), `0` x `401 device_removed`, `0` x `405`.
- All 13 enabled crons `status=ok`, `last_delivery_error=None`; `health_state.json` `consecutive_fails=0`.

## SSOT Lock Artifacts Captured
- Overlay #11: `patches/upstream-hermes/2026-12-02_whatsapp-bridge-reconnect-single-flight-and-version-pin.patch` (`sha256: 09352931b172959d281753b1be44e4cfd697e1c76c1fea74e3f5dcc9b6d7002a`)
- Overlay #12: `patches/upstream-hermes/2026-12-04_whatsapp-bridge-baileys-701.patch` (`sha256: 4fdf9af63ad0013ba917b0023c9144b1fea62451e026a1f7ef43d1cdf0fbfde5`)
- Updated `docs/reconciliation/hermes-runtime-source-lock.json`, `docs/reconciliation/hermes-runtime-tree-manifest.json` (`0` live drift on `scripts/whatsapp-bridge/`), selective deploy manifests (`patch_series_digest` synced), `patches/upstream-hermes/README.md`, and `tests/reconciliation/test_hermes_runtime_reconstruction.py`.
