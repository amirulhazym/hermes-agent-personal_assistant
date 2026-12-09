# Ticket 01: Stage Architecture Diagram & Capture 3 Sanitized Screenshots in `docs/assets/`

**Blocked by:** None (T1.1 merged @ `907de6a2bf`)

## Scope
- Copy Owner-approved `hermes-harness-architecture.png` into `docs/assets/hermes-harness-architecture.png`.
- Capture 3 sanitized high-resolution screenshots into `docs/assets/`:
  1. `screenshot-ci-actions-green.png` (GitHub Actions CI `test` + `pytest` + `guards` green on `main`)
  2. `screenshot-clean-clone-pytest.png` (Clean-clone `pytest tests -q`, `105` med-chain `unittest`, and `secret-scan`/`pii-review`/`manifest-validate` proof)
  3. `screenshot-ops-governance-telemetry.png` (Sanitized live VPS `v0.21.0` runtime, `13` active scheduled jobs, SQLite FTS5 session store, Baileys bridge, and `AGENTS.md` v4 governance)
- Visually inspect all images and confirm zero JIDs, zero medical compound names, zero secrets, and zero personal faces.
