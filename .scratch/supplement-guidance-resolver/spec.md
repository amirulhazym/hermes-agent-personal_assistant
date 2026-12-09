# Spec: Daily Supplement Registration, Resolver Aliases, Guidance & Wiki SSOT Update

**Date:** 2026-12-08
**Pipeline:** `/xcute` (Phase 2 Spec -> Phase 3 Owner Approval Gate -> Phase 4 TDD & Runtime Execution; Phase 5 GitHub PR deferred pending dirty-tree cleanup)
**Owner Decisions Locked:** Q1:A (SSOT + live parity for `scripts/med_resolve.py` with TDD; runtime-only updates for gitignored `~/.hermes/med-schedule.json` and `~/.hermes/med-interactions.json`), Q2:A (execute through Phase 4 + local verification; defer Phase 5 GitHub PR until dirty working tree is resolved), Q3:A (update `~/wiki/wiki/medication-regimen.md` + 1 clean local git commit in `~/wiki`).

## Problem Statement
1. Two newly added daily supplements (**Blackmores Glow Glutathione Plus** and **BiO-LiFE Bio-Zinc Complex**, verified from product labels) are not registered in Hermes runtime configuration (`~/.hermes/med-schedule.json`, `~/.hermes/med-interactions.json`) or `~/wiki/wiki/medication-regimen.md`.
2. `scripts/med_resolve.py` in SSOT (`hermes-agent-personal_assistant-work`) drifted behind live (`~/.hermes/scripts/med_resolve.py`, 2026-11-13) by missing the `magnesium_lysinate` aliases, and neither version resolves aliases for the two new supplements (`blackmores_glutathione`, `biolife_zinc`).
3. Structured optimum timing guidance and risk-tolerance rules (meal/IF window alignment, Calcium-to-Zinc >=2-4h separation, green tea extract with food only and no co-ingestion with brewed green tea, 22.5 mg/day elemental Zinc 30-day cycle then alternate-day maintenance, and Swisse B-Complex sunset after final tablet) need to be codified in Hermes runtime metadata and the Wiki SSOT without disturbing Domino Chain scheduling or cron reminders.

## Solution
1. Close SSOT-vs-live drift in `scripts/med_resolve.py` (sync `magnesium_lysinate` aliases) and add deterministic aliases for `blackmores_glutathione` and `biolife_zinc`, verified via TDD (`tests/guard/test_med_resolve_supplements.py`) before deploying to `~/.hermes/scripts/med_resolve.py`.
2. Register both supplements as non-slot `extras[]` entries in runtime `~/.hermes/med-schedule.json` (v1.5.0, matching the `magnesium_lysinate` pattern so Domino Chain slots A-F and cron reminders remain untouched), add a structured `supplement_guidance` block, and update Swisse B-Complex note to reflect final remaining tablet.
3. Add interaction profiles, global spacing rules, and risk-tolerance guardrails for `blackmores_glutathione`, `biolife_zinc`, and `magnesium_lysinate` in runtime `~/.hermes/med-interactions.json` (v1.1), verifying `med_interact.py validate` remains `ALL SAFE`.
4. Document full product specs, daily schedule, nutrition/IF rules, exercise/sleep guidance, and risk tolerance in `~/wiki/wiki/medication-regimen.md`, verify `~/wiki/lint_md.py` passes, and create 1 local git commit in `~/wiki`.

## User Stories
1. As the owner, I want Hermes to resolve supplement shorthand (`gluta`, `blackmores`, `biozinc`, `biolife zinc`, `zinc`, `magnesium`) to canonical `drug_id` values with empty slot (`""`) so supplement logging never confuses scheduled medication slots.
2. As the owner, I want verified label ingredients, optimum timing guidance, and risk-tolerance guardrails stored in `~/.hermes/med-schedule.json`, `~/.hermes/med-interactions.json`, and `~/wiki/wiki/medication-regimen.md` so Hermes enforces consistent spacing and food/IF rules.
3. As the owner, I want zero regressions to the Domino Chain medication scheduler (`meds` A-F, `dexa_taper.json`, `chain_calc.py`, `chain_monitor.sh`) and strict PDPA separation (keeping health JSONs strictly in gitignored `~/.hermes/` and private `~/wiki`).

## Implementation Decisions
- **PDPA / `.gitignore` Boundary:** `med-schedule.json` and `med-interactions.json` are gitignored in SSOT by design; they are edited strictly in `~/.hermes/` with `.bak-supp-20261208` backups. Only generic resolver code (`scripts/med_resolve.py`) and synthetic unit tests (`tests/guard/test_med_resolve_supplements.py`) live in SSOT.
- **No-Slot Supplement Architecture:** Both new supplements live under `extras[]` (`"supplement": true`, `"type": "daily"`, `"slot": ""`), logged to `diet-log.json -> supplements[]`, never entering `meds` slots or cron reminder chains.
- **Resolver Aliases (`scripts/med_resolve.py`):**
  - `magnesium_lysinate`: `magnesium`, `mag`, `magnesium lysinate glycinate`, `magnesium glycinate`
  - `blackmores_glutathione`: `blackmores`, `gluta`, `glutathione`, `glow glutathione`, `blackmores gluta`
  - `biolife_zinc`: `bio-zinc`, `biozinc`, `biolife zinc`, `bio-life zinc`, `zinc`
- **Wiki SSOT:** Update `~/wiki/wiki/medication-regimen.md` (bump `updated: 2026-12-08`, append changelog v1.3, add Section 14 for Daily Supplements, Optimum Guidance & Risk Tolerance), verify via `python3 ~/wiki/lint_md.py`, commit locally (no push).

## Testing Decisions
- **Unit TDD (`pytest`):** `tests/guard/test_med_resolve_supplements.py` using isolated `HERMES_HOME` tmp fixture (never mutating live state) verifying:
  - All new & magnesium aliases resolve to expected `drug_id` with `slot == ""`.
  - Existing required-drug aliases (`akurit`, `letram`, `dexa`, `cc`, `pyridoxine`) retain exact slot/drug resolution.
  - SSOT `scripts/med_resolve.py` and live `~/.hermes/scripts/med_resolve.py` have identical SHA-256 checksums.
- **Runtime Verification (Read-Only):**
  - `python3 -m json.tool` passes on `~/.hermes/med-schedule.json` and `~/.hermes/med-interactions.json`.
  - `python3 ~/.hermes/scripts/med_resolve.py` CLI smoke checks for `gluta`, `biozinc`, `magnesium`, `letram`, `cc`.
  - `python3 ~/.hermes/scripts/med_interact.py validate` reports `ALL SAFE` and `info`/`check` work for new supplement IDs.
  - `python3 ~/.hermes/scripts/chain_calc.py --next` runs read-only with zero chain errors (`chain_monitor.sh` NOT invoked).
- **Wiki & Guard Checks:** `python3 ~/wiki/lint_md.py` passes; `pii-review.py` on new SSOT files returns exit `0`.

## Out of Scope
- Modifying Domino Chain slots (`meds` A-F), `dexa_taper.json`, `chain_calc.py`, `chain_monitor.sh`, `chain-state.json`, `med-supply.json`, `config.yaml`, `SOUL.md`, `USER.md`, `MEMORY.md`, or restarting `hermes-gateway.service`.
- Phase 5 GitHub PR push/merge (explicitly deferred per Q2:A until dirty working tree cleanup task completes).
