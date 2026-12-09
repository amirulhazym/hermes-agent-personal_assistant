# Ticket 02: Sync `med_resolve.py` Supplement Aliases (SSOT + Live) via TDD

- Status: COMPLETED (2026-12-08 MYT)
- Blocked by: 01-med-schedule-and-interactions

## Scope
- Write failing pytest `tests/guard/test_med_resolve_supplements.py` (Red):
  - Verify `resolve()` maps `gluta`, `blackmores`, `glutathione`, `glow glutathione` -> `blackmores_glutathione` (slot `""`).
  - Verify `resolve()` maps `bio-zinc`, `biozinc`, `biolife zinc`, `zinc` -> `biolife_zinc` (slot `""`).
  - Verify `mag` / `magnesium` -> `magnesium_lysinate` (closes 2026-11-13 drift).
  - Verify zero regression on `letram`, `cc`, `akurit`, `dexa`, `panto`.
  - Verify SHA-256 parity between SSOT `scripts/med_resolve.py` and `~/.hermes/scripts/med_resolve.py`.
- Backup `~/.hermes/scripts/med_resolve.py` as `.bak-supp-20261208`.
- Update `scripts/med_resolve.py` in SSOT with the supplement aliases and deploy identical file to `~/.hermes/scripts/med_resolve.py`.
- Re-run pytest to confirm Green.

## Acceptance Criteria
- Red test fails before implementation and passes (100% Green) after implementation.
- `sha256sum` of SSOT `scripts/med_resolve.py` equals `~/.hermes/scripts/med_resolve.py`.
- Live CLI `med_resolve.py gluta` and `med_resolve.py biozinc` return `ok: true` with empty slot `""`.
