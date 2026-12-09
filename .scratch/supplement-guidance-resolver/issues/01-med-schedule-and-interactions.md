# Ticket 01: Register Supplements & Guidance in Live `med-schedule.json` and `med-interactions.json`

- Status: COMPLETED (2026-12-08 MYT)
- Blocked by: none

## Scope
- Backup `~/.hermes/med-schedule.json` and `~/.hermes/med-interactions.json` as `*.bak-supp-20261208`.
- Update `~/.hermes/med-schedule.json` (v1.4.0 -> v1.5.0):
  - Add `blackmores_glutathione` and `biolife_zinc` under `extras[]` with verified bottle/box active ingredients, Reg No/batch/expiry, dosage, and `supplement: true`.
  - Add `supplement_guidance` block covering timing gaps, IF/food rules, activity/sleep notes, and risk tolerance.
  - Update `b_complex` note: 1 tablet remaining, discontinue once finished.
  - Keep `meds` slots A-F untouched.
- Update `~/.hermes/med-interactions.json` (v1.0 -> v1.1):
  - Add `blackmores_glutathione`, `biolife_zinc`, and `magnesium_lysinate` entries under `drugs`.
  - Add Calcium-Zinc spacing, EGCG/Akurit-2 food-only & no-extra-green-tea rule, and 22.5 mg Zinc 30-day cycle guidance under `global_rules` and `known_unsafe_combinations`.

## Acceptance Criteria
- Both JSON files pass `python3 -m json.tool`.
- `python3 ~/.hermes/scripts/med_interact.py validate` passes with zero unsafe combinations.
- Read-only `python3 ~/.hermes/scripts/chain_calc.py --next` runs cleanly with zero chain regression.
