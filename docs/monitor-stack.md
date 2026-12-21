# Monitoring, Drift Detection & Automated Operations Stack

Live monitoring scripts run under `~/.hermes/scripts/` on the Ubuntu 24.04 VPS. Canonical source copies live under [`scripts/`](../scripts/) and [`scripts/monitor/`](../scripts/monitor/) in this repository.

## Active Monitoring & Maintenance Scripts

| Live Path | Repo Source | Schedule / Trigger | Purpose |
| :--- | :--- | :--- | :--- |
| `~/.hermes/scripts/health_check.py` | `scripts/health_check.py` | Linux system cron (independent of Hermes) | Checks WhatsApp bridge (`GET /health` with `.bridge-token` Bearer auth), cron execution/delivery separation, disk (`>85%`/`>92%`), RAM (`<500MB`/`<250MB`) + swap pressure (`>=80%`), 6h alert dedup, and HTML-escaped Telegram fallback. |
| `~/.hermes/scripts/drift_check.sh` | `scripts/monitor/drift_check.sh` | On-demand & post-deploy gate | Verifies zero unmanaged drift (`PASS drift=0`) between deployed runtime files and `deployed-runtime-reference.json` (`4c215b5ade`). |
| `~/.hermes/scripts/sync_free_models.py` | `scripts/sync_free_models.py` | Daily `05:15 MYT` cron | Probes configured providers (`75` live models discovered), syncs `11` free/fast aliases across root + 8 profiles, and auto-repairs expired OAuth aliases. |
| `~/.hermes/scripts/post_push_smoke.sh` | `scripts/monitor/post_push_smoke.sh` | Every 5 min (user crontab) | Read-only smoke check writing `post-push-smoke.last.json`. |
| `~/.hermes/scripts/auto_after_midnight.sh` | `scripts/monitor/auto_after_midnight.sh` | Daily `01:00 MYT` | Post-midnight diagnostics and health summary. |
| `~/.hermes/scripts/rollback_cleanup.sh` | `scripts/monitor/rollback_cleanup.sh` | Daily `03:00 MYT` | Manages rollback snapshot retention (`rollback_list.sh`, `rollback_restore.sh`). |
| `~/.hermes/scripts/cron_health_report.py` | `scripts/monitor/cron_health_report.py` | Scheduled check | Evaluates cron job health into `cron-health.last.json`. |
| `scripts/nightly_git_hygiene.py` | `scripts/nightly_git_hygiene.py` | Daily `23:55 MYT` (`no_agent: true`) | Runs delta scan, secret/PII/reconciliation guards, and stale-branch audit, followed by `nightly-autofix-30m` (`00:25 MYT`) and `01:55 MYT` closure watchdog. |

## Live Receipts (Runtime Only, Excluded from Git)
- `~/.hermes/logs/post-push-smoke.last.json`
- `~/.hermes/logs/cron-health.last.json`
- `~/.hermes/logs/deployed-runtime-reference.json` (synced to `4c215b5ade`)
- `~/.hermes/logs/drift-baseline.txt`
- `~/.hermes/logs/git-nightly-receipt.md`
- `~/.hermes/cache/free-models-sync.json`

Config template: [`docs/monitor-config.example.md`](monitor-config.example.md). Rollback procedure: [`docs/rollback-restore.md`](rollback-restore.md).
