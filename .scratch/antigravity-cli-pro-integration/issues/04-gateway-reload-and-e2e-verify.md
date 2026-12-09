# Ticket 04: Reload Gateway & Verify Live Parity (AGY Skill + Tavily + LightClawBot + WhatsApp)

- Status: COMPLETED (2026-12-06 MYT)
- Blocked by: 02-antigravity-cli-skill-v1521, 03-wiki-runbook-and-gdocs-publish

## Acceptance Criteria
- Controlled restart of `hermes-gateway.service`.
- Verify WhatsApp `/health` returns `HTTP 200 connected` (`0` 401 errors), Telegram `connected`.
- Confirm `antigravity-cli` skill indexed, Tavily search active, and LightClawBot metrics reporter silent (`collect-log-auth.json` = `rejected`).
- Run `secret-scan`, `pii-review`, `whitespace-review`, and `run_contract_tests.sh` -> all PASS.
