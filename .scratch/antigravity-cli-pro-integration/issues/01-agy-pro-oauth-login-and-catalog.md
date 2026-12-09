# Ticket 01: Authenticate `agy` v1.5.21 with Pro Account & Capture Model Catalog

- Status: COMPLETED (2026-12-06 MYT)
- Blocked by: none

## Acceptance Criteria
- Launch `agy` in `tmux` session `agy-auth`, capture OAuth URL, complete sign-in with the owner's Google account (email redacted) via pasted auth code.
- `agy models` exits `0` and lists available Pro model slugs.
- One-shot `agy -p "reply with OK" --model "<verified-model>" --effort low --output-format json` exits `0`.
- Clean up `agy-auth` tmux session; zero credentials exposed in logs or repo.
