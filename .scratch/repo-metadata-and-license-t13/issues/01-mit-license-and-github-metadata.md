# Ticket 01: MIT LICENSE, TDD Guard & GitHub Repo Description/Topics

**Blocked by:** None (T1.2 merged @ `db7b929b63`)

## Acceptance Criteria
- `LICENSE` at repo root passes `tests/guard/test_repo_license.py` (Red -> Green).
- GitHub API `GET /repos/amirulhazym/hermes-agent-personal_assistant` returns non-null `description`, 7 target `topics`, and MIT `license` after PR merge.
- All 5 local guards and all 3 CI jobs (`test`, `pytest`, `guards`) pass green.
