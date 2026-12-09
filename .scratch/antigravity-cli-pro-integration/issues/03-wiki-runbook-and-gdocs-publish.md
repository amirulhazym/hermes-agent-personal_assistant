# Ticket 03: Author Wiki Runbook & Publish Verified Google Doc to Drive

- Status: COMPLETED (2026-12-06 13:14 MYT)
- Blocked by: 01-agy-pro-oauth-login-and-catalog

## Acceptance Criteria
- Author `~/wiki/runbooks/operate-antigravity-cli.md` matching `SCHEMA.md` frontmatter and `verb-object.md` naming, including live Pro model list, command table, `-p` vs bare `agy`, WhatsApp prompt templates, and token/architecture notes for interview showcase.
- Register in `~/wiki/index.md`, pass `~/wiki/lint_md.py`, commit in `~/wiki`.
- Publish one-way snapshot via `md2ops.py --source ... -> format_doc_v2.py -> verify_doc.py --expect-source ...` (`exit 0`), place in verified Hermes Drive folder, and confirm parent folder ID + clickable URL.

## Verified Delivery
- Wiki commit: `runbooks/operate-antigravity-cli.md @ fa1a09d` (`lint_md.py`: `0 violation(s)`)
- Google Docs URL: https://docs.google.com/document/d/1Jlrag0WyBjKfDfbrWshpABZv8IqEpjS07pKEs4-jHhc/edit
- Drive Folder: `Hermes Agent ` (`1Y7v0aObBAbOYFPfJC9h_qvDlQDSh-NVo`)
- `verify_doc.py` (with C11 `--expect-source`): `PASS` (`0` defects, `0` blockers, `7` headings, `3` tables)
