# Ticket 01: Sandbox & Live Upgrade to Baileys 7.0.1 + Official QR Pairing

- Status: COMPLETED (2026-12-04 00:39 MYT)
- Blocked by: none

## Verification Evidence
- Sandbox `/tmp/wa-baileys-sandbox` upgraded `7.0.0-rc13` -> `7.0.1`; `22/22` tests passed.
- Live bridge backed up and upgraded to `@whiskeysockets/baileys@7.0.1` (`--save-exact`); `22/22` tests passed.
- Corrupt session archived; official `node bridge.js --pair-only` QR scan completed (`515` handled via `teardownSocket`, `pairingCode: None`, device `:7`).
