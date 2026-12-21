# Developer Onboarding, Testing & Release Workflow (`AGENTS.md` v4)

This guide covers local verification, TDD development, pre-merge security guards, and release governance for `hermes-agent-personal_assistant`. It supersedes the historical July 2026 `hermes-live` branch workflow.

---

## 1. Repository Boundaries

- **Sole SSOT Development Repository (VPS):** `/home/ubuntu/hermes-agent-personal_assistant-work`
- **Sole Permanent Branch:** `main` (`origin/main`)
- **Temporary Publication Branches:** `feat/<slug>` or `docs/<slug>` for PR review, deleted immediately after squash-merge to `main`.
- **Forbidden Direct Edits:** Never develop directly inside `/home/ubuntu/.hermes/` or `/home/ubuntu/.hermes/hermes-agent/`.

---

## 2. Clean-Clone Onboarding & Local Testing

No VPS runtime, private config, or API keys are required to run standalone tests:

```bash
git clone https://github.com/amirulhazym/hermes-agent-personal_assistant.git
cd hermes-agent-personal_assistant
python3 -m venv .venv
.venv/bin/pip install -r requirements-test.txt

# Standalone pytest suite (0 collection errors)
.venv/bin/pytest tests -q

# Deterministic safety-chain & clause-bound parser unittests (127 tests)
python3 -m unittest discover -s scripts/med_chain/tests -p "test_*.py"
python3 -m unittest scripts.test_chain_adapter scripts.test_chain_llm scripts.test_effective_done scripts.test_cc_atomic scripts.test_dexa_dose_dataflow hooks.med-auto-confirm.test_time_parse
python3 -m unittest hooks.med-auto-confirm.test_med_auto_confirm
```

To opt into the 28 upstream framework overlay tests against a mounted `NousResearch/hermes-agent` checkout, run `pytest tests --include-framework-tests` (or set `HERMES_INCLUDE_FRAMEWORK_TESTS=1`).

---

## 3. 5-Phase `/xcute` Engineering Pipeline

All non-trivial changes follow [`skills/operator/xcute/SKILL.md`](../skills/operator/xcute/SKILL.md) and [`AGENTS.md`](../AGENTS.md):

1. **Fact-Finding:** Inspect live code, tests, and logs first; surface only real branching design decisions.
2. **Spec & Vertical Slices:** Define exact scope, interfaces, test targets, and out-of-scope boundaries.
3. **Owner Approval Gate:** Present a concise review brief before mutating tracked files.
4. **TDD Execution:** Write failing tests first (Red), implement minimal clean code (Green), check LF line endings with `git diff`.
5. **5 Mandatory Local Guards & Protected PR Release:**

```bash
bash scripts/guard/secret-scan.sh --tree
python3 scripts/guard/pii-review.py --diff origin/main..HEAD
python3 scripts/guard/manifest_recompute.py docs/reconciliation/v3-source-coverage-manifest.json HEAD
bash scripts/guard/manifest-validate.sh docs/reconciliation/v3-source-coverage-manifest.json $(git rev-parse HEAD)
bash scripts/run_contract_tests.sh
```

---

## 4. Protected PR & Exact-SHA Promotion

1. Push temporary branch `feat/<slug>` or `docs/<slug>` and open a Pull Request against `main`.
2. Verify all 3 GitHub Actions CI jobs pass green (`test`, `pytest`, `guards`).
3. Obtain explicit exact-SHA owner authorization (`APPROVE RELEASE <full-sha>`).
4. Squash-merge to `main`, delete the remote branch, and fast-forward sync VPS `main` (`0 ahead / 0 behind`).
5. Deploy managed runtime paths via `scripts/deploy_hermes_runtime.py` and verify `bash scripts/monitor/drift_check.sh` reports `PASS drift=0`.

---

## 5. Nightly Hygiene Collision Fence (`MYT`)

| Time (MYT) | Job | Scope |
| :--- | :--- | :--- |
| **`23:55`** | `nightly-git-hygiene` (`no_agent: true`) | Audits daily git delta, secret/PII/reconciliation guards, and stale branches; never pushes to `main`. |
| **`00:25`** | `nightly-autofix-30m` | Bounded, reversible local remediation; governance (`AGENTS.md`), secrets, medical state, and service restarts stay owner-gated. |
| **`01:55`** | `nightly-git-closure-watchdog` | Independent closure verification and Telegram status summary. |

Always finish, commit on your PR branch, or checkpoint work before **`23:50 MYT`**.
