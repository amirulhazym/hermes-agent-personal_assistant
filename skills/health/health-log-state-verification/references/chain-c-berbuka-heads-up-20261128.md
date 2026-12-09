# Slot C printing `~08:20` on an OD phase — berbuka heads-up, not a bug (2026-11-28)

Morning confirm: *"Dah makan akurit dan pyridoxine pagi jam 8.03am"*, phase OD (`dexa_taper_lookup` → C dose 0).

## Raw sequence

```
med_resolve.py akurit       → {"ok": true, "drug_id": "akurit_2",  "slot": "A", "drug": "Akurit-2",   "dosage": "4 tablet"}
med_resolve.py pyridoxine   → {"ok": true, "drug_id": "pyridoxine", "slot": "A", "drug": "Pyridoxine", "dosage": "3 tablet"}

med_confirm.py A akurit_2 --at 08:03
  → {"ok": false, "error": "REJECTED: source-backed CONFIRM_INTAKE required"}

med_confirm.py A akurit_2 --at 08:03 --source-text "Dah makan akurit dan pyridoxine pagi jam 8.03am"
  → ok:true, overall:"partial",     akurit_2 taken 08:03
med_confirm.py A pyridoxine --at 08:03 --source-text "Dah makan akurit dan pyridoxine pagi jam 8.03am"
  → ok:true, overall:"completed",   akurit_2 + pyridoxine taken 08:03
```

Two drug-level writes were used; §2a's slot-level `--at` would have done the same in one call. The `--source-text`
requirement applies to the drug-level path exactly as documented.

## The chain string that looked wrong

```
chain_calc.py --display
A ✅ 08:03 → B ~09:03 → C ~08:20 → F — → D — → E ~20:00
```

`C ~08:20` was 13 minutes in the future at 08:07 while B (the actual next dose) sat at 09:03.

## Why

```
if_berbuka.py --json
{"ok": true, "basis_date": "2026-11-27", "basis_time": "17:20", "fast_now_h": 14.79,
 "target": "10:20", "heads_up": "08:20", "lead_h": 2.0, "min_target": "09:20", "median_target": "11:44"}
```

`calculate_ready_time('C')` short-circuits to `berbuka_target_hhmm()` when `get_dexa_dose('C')` is 0 — and that
function returns `plan['heads_up']`, i.e. target − 2 h. Anchor 17:20 → 17 h target 10:20 → heads-up 08:20.

So C's entry is the merged "Waktu Berbuka IF & CC" alert time, not a dose gap. Correct reply shape: A logged;
next **dose** B ~09:03 (levetiracetam + dexa 4 mg); C = CC riding berbuka; D inactive (OD); E ~20:00.

## CLI shape notes

- `chain_calc.py --json` → `Unknown arg: --json`; bare `chain_calc.py` prints the JSON.
- Top-level key is `slots` — `slot_states` raises `KeyError: 'slot_states'`.
- Bare call exited 1 while slots B–F were pending; exit code is not the verdict.
- `chain_calc.py --taper-display` for the day's dose: `Phase: OD | Total: 4mg/day | Dose: 4mg (8am) | Next change: in 3 days → 3mg (OD)`.
