# Implementation Plan: Daily Supplement Registration, Resolver Aliases, Guidance & Wiki SSOT

**Date:** 2026-12-08
**Pipeline:** `/xcute`
**Spec:** `.scratch/supplement-guidance-resolver/spec.md`
**Locked Decisions:** Q1:A, Q2:A (Phase 5 PR deferred pending dirty-tree cleanup), Q3:A (local wiki commit)

## Tasks

1. **Ticket 01 (`med_resolve.py` TDD + Live Parity):**
   - Step 1 (Red): Create `tests/guard/test_med_resolve_supplements.py` covering `magnesium_lysinate`, `blackmores_glutathione`, `biolife_zinc` aliases (`slot == ""`), core medication non-regression, and SSOT-vs-live SHA-256 parity. Run `pytest` -> verify Red.
   - Step 2 (Green): Update `scripts/med_resolve.py` in SSOT -> backup live `~/.hermes/scripts/med_resolve.py` (`.bak-supp-20261208`) -> copy SSOT to live -> re-run `pytest` -> verify Green.

2. **Ticket 02 (Runtime `med-schedule.json` v1.5.0 & `med-interactions.json` v1.1):**
   - Backup both live JSON files (`.bak-supp-20261208`).
   - Add `blackmores_glutathione` and `biolife_zinc` to `extras[]`, add `supplement_guidance`, and update `b_complex` note in `~/.hermes/med-schedule.json`.
   - Add interaction records, timing notes, and risk-tolerance guardrails for `blackmores_glutathione`, `biolife_zinc`, and `magnesium_lysinate` in `~/.hermes/med-interactions.json`.
   - Validate JSON syntax and run `med_interact.py validate`.

3. **Ticket 03 (Wiki SSOT Update & Local Commit):**
   - Update `/home/ubuntu/wiki/wiki/medication-regimen.md` with full verified supplement catalog, optimum schedule, nutrition/IF/activity guidance, and risk-tolerance safety net.
   - Run `python3 /home/ubuntu/wiki/lint_md.py` -> verify pass.
   - Commit locally in `/home/ubuntu/wiki` (`docs(wiki): add daily supplements, optimum guidance, and risk tolerance`).

4. **Ticket 04 (Verification & Zero-Regression Read-Back):**
   - Run full CLI smoke checks (`med_resolve.py`, `med_interact.py`, read-only `chain_calc.py --next`).
   - Run PII check on new SSOT files.
   - Deliver concise execution receipt with exact file hashes, backups, and read-back proofs (no Phase 5 push per Q2:A).
