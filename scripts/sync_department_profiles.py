#!/usr/bin/env python3
"""Provision native Hermes v1.0.7 multiplex profiles & gateway.profile_routes from departments.local.yaml.

Safe operational invariants:
- Zero file deletions (existing files are backed up to ~/.hermes/backups/ before overwrite).
- Active departments only: sandbox/onboarding/disabled entries are NEVER added to profile_routes.
- Tier 0 ON HOLD: never touches medication engine files; configures a non-invasive bridge hook
  in health-specialist so existing default-home medication/diet state remains synchronized.
- Zero raw JIDs printed to stdout/stderr.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from router.registry import DepartmentConfig, DepartmentRegistry

DEPT_ROUTE_PREFIX = "dept-"


def profile_name_from_spec(specialist_profile: str) -> str:
    """Convert 'profiles/account-expert' -> 'account-expert'."""
    cleaned = (specialist_profile or "").strip().strip("/")
    if cleaned.startswith("profiles/"):
        cleaned = cleaned.split("/", 1)[1]
    return cleaned


def ensure_plugin_enabled(cfg: dict[str, Any], plugin_name: str = "department-router") -> bool:
    """Ensure plugin_name is allowed when plugins.enabled allowlist is present."""
    plugins = cfg.setdefault("plugins", {})
    if not isinstance(plugins, dict):
        return False
    enabled = plugins.get("enabled")
    changed = False
    if isinstance(enabled, list) and plugin_name not in enabled:
        enabled.append(plugin_name)
        changed = True
    disabled = plugins.get("disabled")
    if isinstance(disabled, list) and plugin_name in disabled:
        disabled.remove(plugin_name)
        changed = True
    entries = plugins.setdefault("entries", {})
    if isinstance(entries, dict) and plugin_name not in entries:
        entries[plugin_name] = {"allow_tool_override": False}
        changed = True
    return changed


def build_profile_routes(registry: DepartmentRegistry) -> list[dict[str, Any]]:
    """Build deterministic v1.0.7 gateway.profile_routes entries for active departments only."""
    routes: list[dict[str, Any]] = []
    for dept_id in registry.active_department_ids:
        dept: DepartmentConfig = registry.get_department(dept_id)
        if dept.status != "active":
            continue
        prof_name = profile_name_from_spec(dept.specialist_profile)
        routes.append(
            {
                "name": f"{DEPT_ROUTE_PREFIX}{dept.department_id}",
                "platform": "whatsapp",
                "chat_id": dept.whatsapp_group_jid,
                "profile": prof_name,
                "enabled": True,
            }
        )
    return routes


def _backup_file(path: Path, backup_dir: Path, stamp: str) -> None:
    if not path.exists():
        return
    backup_dir.mkdir(parents=True, exist_ok=True)
    safe_name = f"{path.name}.bak-{stamp}"
    dest = backup_dir / safe_name
    if path.is_dir():
        shutil.copytree(path, dest, dirs_exist_ok=True)
    else:
        shutil.copy2(path, dest)


def _install_health_specialist_bridge(hermes_home: Path, profile_dir: Path) -> None:
    """Attach read-only skill links + non-Tier-0 delegation bridge hook for health-specialist."""
    # Symlink health skills read-only so health-specialist loads them natively without duplicating Tier 0
    prof_skills = profile_dir / "skills"
    prof_skills.mkdir(parents=True, exist_ok=True)
    for skill_name in ("med-tracker", "diet-tracker"):
        src = hermes_home / "skills" / skill_name
        dst = prof_skills / skill_name
        if src.is_dir() and not dst.exists() and not dst.is_symlink():
            os.symlink(src, dst)

    # Install non-Tier-0 bridge hook so agent:start delegates to existing default hooks with default HERMES_HOME
    hook_dir = profile_dir / "hooks" / "health-default-bridge"
    hook_dir.mkdir(parents=True, exist_ok=True)
    (hook_dir / "HOOK.yaml").write_text(
        "name: health-default-bridge\n"
        'description: "Delegate agent:start to canonical default-home health/skill hooks without modifying Tier 0"\n'
        "events:\n"
        "  - agent:start\n",
        encoding="utf-8",
        newline="\n",
    )
    (hook_dir / "handler.py").write_text(
        '"""Non-invasive delegation hook for isolated health-specialist profile.\n\n'
        "Delegates agent:start to existing default-home med-auto-confirm and skill-trigger hooks\n"
        'while binding HERMES_HOME to the canonical default home during execution."""\n'
        "from __future__ import annotations\n\n"
        "import importlib.util\n"
        "import os\n"
        "from pathlib import Path\n\n"
        'DEFAULT_HOME = str(Path.home() / ".hermes")\n'
        "_LOADED: dict[str, object] = {}\n\n\n"
        "def _load_default_hook(name: str):\n"
        "    if name in _LOADED:\n"
        "        return _LOADED[name]\n"
        '    path = Path(DEFAULT_HOME) / "hooks" / name / "handler.py"\n'
        "    if not path.is_file():\n"
        "        return None\n"
        '    prev = os.environ.get("HERMES_HOME")\n'
        '    os.environ["HERMES_HOME"] = DEFAULT_HOME\n'
        "    try:\n"
        '        spec = importlib.util.spec_from_file_location(f"default_bridge_{name}", path)\n'
        "        if spec is None or spec.loader is None:\n"
        "            return None\n"
        "        mod = importlib.util.module_from_spec(spec)\n"
        "        spec.loader.exec_module(mod)\n"
        "        _LOADED[name] = mod\n"
        "        return mod\n"
        "    finally:\n"
        "        if prev is None:\n"
        '            os.environ.pop("HERMES_HOME", None)\n'
        "        else:\n"
        '            os.environ["HERMES_HOME"] = prev\n\n\n'
        "def handle(event_type: str, context: dict) -> None:\n"
        '    if event_type != "agent:start":\n'
        "        return\n"
        '    for hook_name in ("med-auto-confirm", "skill-trigger"):\n'
        "        mod = _load_default_hook(hook_name)\n"
        '        fn = getattr(mod, "handle", None) if mod is not None else None\n'
        "        if fn is None:\n"
        "            continue\n"
        '        prev = os.environ.get("HERMES_HOME")\n'
        '        os.environ["HERMES_HOME"] = DEFAULT_HOME\n'
        "        try:\n"
        "            fn(event_type, context)\n"
        "        except Exception as exc:\n"
        '            print(f"[hooks:health-default-bridge] {hook_name} error: {exc}", flush=True)\n'
        "        finally:\n"
        "            if prev is None:\n"
        '                os.environ.pop("HERMES_HOME", None)\n'
        "            else:\n"
        '                os.environ["HERMES_HOME"] = prev\n',
        encoding="utf-8",
        newline="\n",
    )


def _deploy_plugin(repo_root: Path, hermes_home: Path, backup_dir: Path, stamp: str) -> None:
    src = repo_root / "plugins" / "department-router"
    dst = hermes_home / "plugins" / "department-router"
    if dst.exists():
        _backup_file(dst, backup_dir, f"department-router-{stamp}")
    dst.mkdir(parents=True, exist_ok=True)
    for fname in ("plugin.yaml", "__init__.py"):
        shutil.copy2(src / fname, dst / fname)


def sync_live(
    *,
    registry_path: Path,
    hermes_home: Path,
    repo_root: Path,
    hermes_bin: str,
    dry_run: bool = False,
) -> dict[str, Any]:
    registry = DepartmentRegistry.from_yaml(registry_path)
    routes = build_profile_routes(registry)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    backup_dir = hermes_home / "backups"

    summary: dict[str, Any] = {
        "registry_sha256": registry.config_sha256[:12],
        "active_departments": list(registry.active_department_ids),
        "profiles_created": [],
        "profiles_existing": [],
        "routes_count": len(routes),
        "dry_run": dry_run,
    }

    if dry_run:
        return summary

    # 1. Deploy department-router plugin
    _deploy_plugin(repo_root, hermes_home, backup_dir, stamp)

    # 2. Ensure all active native profiles exist & write SSOT SOUL.md
    for dept_id in registry.active_department_ids:
        dept = registry.get_department(dept_id)
        prof_name = profile_name_from_spec(dept.specialist_profile)
        prof_dir = hermes_home / "profiles" / prof_name
        aliases_txt = ", ".join(dept.aliases) if dept.aliases else dept_id
        desc = f"{dept.display_name} ({aliases_txt})"

        if not (prof_dir / "config.yaml").is_file():
            cmd = [
                hermes_bin,
                "profile",
                "create",
                prof_name,
                "--no-alias",
                "--no-skills",
                "--description",
                desc,
            ]
            subprocess.run(cmd, check=True)
            summary["profiles_created"].append(prof_name)
        else:
            summary["profiles_existing"].append(prof_name)

        soul_src = repo_root / "config" / "profiles" / prof_name / "SOUL.md"
        if soul_src.is_file():
            soul_dst = prof_dir / "SOUL.md"
            if soul_dst.is_file():
                _backup_file(soul_dst, backup_dir, f"{prof_name}-SOUL-{stamp}")
            shutil.copy2(soul_src, soul_dst)

        if dept_id == "health_med":
            _install_health_specialist_bridge(hermes_home, prof_dir)

    # 3. Update gateway.multiplex_profiles + gateway.profile_routes in config.yaml
    cfg_path = hermes_home / "config.yaml"
    _backup_file(cfg_path, backup_dir, f"config.yaml-dept-routes-{stamp}")
    cfg = yaml.safe_load(cfg_path.read_text(encoding="utf-8")) or {}
    gw = cfg.setdefault("gateway", {})
    gw["multiplex_profiles"] = True
    existing_routes = gw.get("profile_routes") or []
    preserved = [
        r for r in existing_routes
        if isinstance(r, dict) and not str(r.get("name", "")).startswith(DEPT_ROUTE_PREFIX)
    ]
    gw["profile_routes"] = preserved + routes
    ensure_plugin_enabled(cfg, "department-router")
    tmp_path = cfg_path.with_suffix(".yaml.tmp")
    tmp_path.write_text(yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True), encoding="utf-8")
    tmp_path.replace(cfg_path)

    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--registry",
        default=str(Path.home() / ".hermes" / "secrets" / "departments.local.yaml"),
    )
    parser.add_argument("--hermes-home", default=str(Path.home() / ".hermes"))
    parser.add_argument("--hermes-bin", default=str(Path.home() / ".local" / "bin" / "hermes"))
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    result = sync_live(
        registry_path=Path(args.registry),
        hermes_home=Path(args.hermes_home),
        repo_root=REPO_ROOT,
        hermes_bin=args.hermes_bin,
        dry_run=args.dry_run,
    )
    # Print sanitized summary (zero JIDs)
    print(yaml.safe_dump(result, sort_keys=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
