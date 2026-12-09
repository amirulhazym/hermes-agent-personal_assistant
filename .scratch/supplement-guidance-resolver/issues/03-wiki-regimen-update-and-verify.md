# Ticket 03: Update `~/wiki/wiki/medication-regimen.md`, Lint & Local Commit

- Status: COMPLETED (2026-12-08 MYT)
- Blocked by: 01-med-schedule-and-interactions, 02-med-resolve-aliases-and-tdd

## Scope
- Update `/home/ubuntu/wiki/wiki/medication-regimen.md` (bump `updated: 2026-12-08`, changelog v1.3):
  - Add Section 2.8: Daily Supplements, Optimum Guidance & Risk Tolerance (verified Blackmores & BiO-LiFE specs, Magnesium, Lutein, Swisse B-Complex 1-tab retirement, timing gaps, IF/food/coffee/green-tea/oat rules, exercise/sleep guidance, and red-flag stop criteria).
- Run `python3 /home/ubuntu/wiki/lint_md.py` to confirm wiki formatting compliance.
- Create 1 clean local commit in `/home/ubuntu/wiki` (no push).

## Acceptance Criteria
- `lint_md.py` passes with zero errors.
- `git -C /home/ubuntu/wiki status` is clean after the single local commit.
- Read-back confirms exact active ingredient figures and risk tolerance rules match verified labels.
