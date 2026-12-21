# RUNBOOK: Hermes Operations & Incident Recovery (Ubuntu 24.04 VPS, v1.0.7)

- **Last Updated:** `2026-12-21`
- **Live Runtime Authority:** `/home/ubuntu/.hermes` (`Hermes Agent v1.0.7`, Python `3.14.9`)
- **Sole SSOT Development Repo:** `/home/ubuntu/hermes-agent-personal_assistant-work` (`main`)
- **Governance Policy:** [`AGENTS.md`](AGENTS.md) v4

> **Security Note:** Never commit raw VPS IP addresses, `.env` secrets, OAuth tokens, or WhatsApp group JIDs to Git. Configure an SSH host alias (`hermes-vps`) in local `~/.ssh/config`.

---

## 1. Live System Topology

| Component | Path / Port | Management Boundary |
| :--- | :--- | :--- |
| **SSOT Repo** | `/home/ubuntu/hermes-agent-personal_assistant-work` | Sole Git development repo (`main` only permanent branch) |
| **Runtime Home (`$HERMES_HOME`)** | `/home/ubuntu/.hermes` | Managed via `scripts/deploy_hermes_runtime.py`; never direct-edit tracked scripts |
| **Upstream Framework** | `/home/ubuntu/.hermes/hermes-agent` | `v1.0.7` (`364f6582025d`) + 4 pinned overlays (`docs/reconciliation/hermes-v107-runtime-lock.json`) |
| **Gateway Service** | `systemd --user hermes-gateway.service` | ExecStart `/home/ubuntu/.local/bin/hermes`; 4/4 platforms live |
| **WhatsApp Loopback Bridge** | `127.0.0.1:3000` | Node.js Baileys `7.0.1` + per-session `.bridge-token` + `wa-version.json` pin |
| **Webapp & Mobile HTTPS** | `127.0.0.1:9120` behind Caddy `:29800` | Reverse proxy config in `/etc/caddy/acli.d/sites/hermes-webui.caddy` |
| **Isolated Specialist Profiles** | `/home/ubuntu/.hermes/profiles/*` (`8` active) | Synced via `scripts/sync_department_profiles.py` from private `departments.local.yaml` |
| **Private Secrets (Outside Git)** | `~/.hermes/.env`, `~/.hermes/secrets/departments.local.yaml`, `~/secrets/huawei_tokens.json` | `chmod 700` dirs, `chmod 600` files |

---

## 2. Read-Only Health & Status Checks

```bash
ssh hermes-vps

# 1. Gateway service & platform connectivity
systemctl --user status hermes-gateway.service --no-pager
journalctl --user -u hermes-gateway.service -n 50 --no-pager

# 2. Independent health monitor (safe dry-run, no alerts sent)
python3 /home/ubuntu/.hermes/scripts/health_check.py --dry-run
python3 /home/ubuntu/.hermes/scripts/health_check.py --self-test

# 3. SSOT-to-runtime drift verification (must return PASS drift=0)
cd /home/ubuntu/hermes-agent-personal_assistant-work
bash scripts/monitor/drift_check.sh

# 4. Resource & database headroom
free -h && df -h /
ls -lh /home/ubuntu/.hermes/state.db
```

---

## 3. Service Lifecycle (Explicit Owner Approval Required for Restarts)

```bash
# Check Caddy reverse proxy config before any reload
sudo caddy validate --config /etc/caddy/Caddyfile

# Controlled gateway restart (only after owner approval and drift_check PASS)
systemctl --user restart hermes-gateway.service
systemctl --user is-active hermes-gateway.service

# Confirm listening loopback/proxy ports (:3000 bridge, :9120 webapp, :29800 Caddy)
ss -tlnp | grep -E ':(3000|9120|29800)\b'
```

---

## 4. Deployment, Profile Sync & Free-Model Sync

1. **Sync SSOT after PR merge to `main`:**
   ```bash
   cd /home/ubuntu/hermes-agent-personal_assistant-work
   git checkout main && git pull --ff-only origin main
   ```
2. **Deploy managed scripts/hooks/skills (hash-verified, backup-first, zero deletions):**
   ```bash
   python3 scripts/deploy_hermes_runtime.py
   bash scripts/monitor/drift_check.sh
   ```
3. **Sync 8 isolated department profiles & `gateway.profile_routes`:**
   ```bash
   python3 scripts/sync_department_profiles.py --dry-run
   # Apply only after reviewing dry-run output:
   python3 scripts/sync_department_profiles.py
   ```
4. **Manual free-model catalog sync (also runs daily at `05:15 MYT`):**
   ```bash
   python3 scripts/sync_free_models.py --dry-run
   ```

---

## 5. Backups, SQLite Recovery & Rollback

- **Pre-v1.0.7 Full Snapshot:** Preserved intact in `~/.hermes/backups/pre-v1-upgrade-20261218/`.
- **SQLite `state.db` Integrity Check (Read-Only):**
  ```bash
  python3 -c 'import sqlite3; c=sqlite3.connect("file:/home/ubuntu/.hermes/state.db?mode=ro", uri=True); print(c.execute("PRAGMA quick_check").fetchall())'
  ```
- **SQLite Recovery Policy (`C-01`):** Active retention is configured to `retention_days: 60` (`auto_prune: false`). Before any manual rebuild, back up `state.db` under `~/.hermes/backups/`, verify MD5 checksum against off-VPS Google Drive archive, and never delete the corrupt snapshot without explicit owner approval.
- **Runtime Rollback Tool:** See [`docs/rollback-restore.md`](docs/rollback-restore.md). Always run `--dry-run` first; production restore requires explicit owner authorization.

---

## 6. Troubleshooting Matrix

| Symptom | First Diagnostic Command | Verified Cause / Resolution |
| :--- | :--- | :--- |
| `health_check.py` fails on `/health` with `401` | Check `~/.hermes/whatsapp/session/.bridge-token` | `v1.0.7` requires `Authorization: Bearer <token>` header; ensure deployed `health_check.py` matches `main`. |
| `/xcute` returns `Unknown command` in a department group | Inspect `~/.hermes/profiles/<dept>/config.yaml` (`skills.external_dirs`) | Run `scripts/sync_department_profiles.py` so `skills.external_dirs` includes `~/.agents/skills` and `~/.hermes/skills`. |
| WhatsApp group silently ignored | `journalctl --user -u hermes-gateway.service \| grep department-router` | Fail-closed plugin skipped an unconfigured/sandbox group (logs 10-char `chat_fp` only); verify entry in `~/.hermes/secrets/departments.local.yaml`. |
| WhatsApp `401 conflict: device_removed` | Check `~/.hermes/whatsapp/bridge.log` and `wa-version.json` | Confirm `v107-whatsapp-bridge-keepalive-and-persist-pin` patch is applied; re-pair via `hermes whatsapp` only if session revoked. |
| `drift_check.sh` reports drift > 0 | `bash scripts/monitor/drift_check.sh` | Reconcile intentional live edits into SSOT via PR, then redeploy via `scripts/deploy_hermes_runtime.py`. |
| Nightly cron collision risk (`23:55` / `00:25 MYT`) | `git status -sb` before `23:50 MYT` | Finish or commit work on a PR branch before `23:50 MYT` so `nightly_git_hygiene.py` never collides with dirty working trees. |
