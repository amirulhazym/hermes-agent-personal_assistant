#!/usr/bin/env python3
"""Provision & harden native Hermes v1.0.7 multiplex profiles & gateway.profile_routes from departments.local.yaml.

Safe operational invariants:
- Zero file deletions (existing files & legacy symlinks are backed up/moved to ~/.hermes/backups/).
- Active departments only: sandbox/onboarding/disabled entries are NEVER added to profile_routes.
- Tier 0 ON HOLD: never touches medication engine files; configures a non-invasive mtime-reloading
  bridge hook in health-specialist so default-home medication/diet hooks stay live & synchronized.
- Inherits operational root config (command_allowlist, approvals, terminal, memory, compression,
  session_reset, skills.external_dirs, model_aliases, fallback_model) into every active profile so
  /xcute, agent-reach, and department skills load cleanly with zero security warnings or 301s hangs.
- Enables hermes-session-reset-policy and disables unused qqbot/weixin bloat without deleting files.
- Zero raw JIDs printed to stdout/stderr.
"""
from __future__ import annotations

import argparse
import copy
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

INHERITED_ROOT_KEYS = (
    "command_allowlist",
    "approvals",
    "terminal",
    "memory",
    "compression",
    "session_reset",
    "model_aliases",
    "fallback_model",
    "fallback_providers",
)

PROFILE_ENABLED_PLUGINS = (
    "department-router",
    "hermes-session-reset-policy",
    "search-cascade",
    "hybrid-web",
    "web-trafilatura",
    "antigravity-provider",
    "openai-codex",
)

PROFILE_SYNCED_PLUGINS = (
    "hermes-session-reset-policy",
    "department-router",
    "search-cascade",
    "hybrid-web",
)

ROOT_REQUIRED_PLUGINS = (
    "department-router",
    "hermes-session-reset-policy",
    "search-cascade",
    "hybrid-web",
    "web-trafilatura",
)

DISABLED_BLOAT_PLUGINS = (
    "qqbot",
    "weixin",
)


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


def ensure_plugin_disabled(cfg: dict[str, Any], plugin_name: str) -> bool:
    """Disable plugin_name in config without deleting any files from disk."""
    plugins = cfg.setdefault("plugins", {})
    if not isinstance(plugins, dict):
        return False
    changed = False
    enabled = plugins.get("enabled")
    if isinstance(enabled, list) and plugin_name in enabled:
        enabled.remove(plugin_name)
        changed = True
    disabled = plugins.setdefault("disabled", [])
    if isinstance(disabled, list) and plugin_name not in disabled:
        disabled.append(plugin_name)
        changed = True
    return changed


def sanitize_mcp_servers(cfg: dict[str, Any]) -> bool:
    """Remove deprecated v1.0.7 MCP fields (e.g. tavily.connect_timeout) without deleting servers."""
    mcp = cfg.get("mcp_servers")
    if not isinstance(mcp, dict):
        return False
    changed = False
    for _name, entry in mcp.items():
        if isinstance(entry, dict) and "connect_timeout" in entry:
            entry.pop("connect_timeout", None)
            changed = True
    return changed


def apply_profile_inheritance(
    root_cfg: dict[str, Any],
    profile_cfg: dict[str, Any],
    hermes_home: Path,
) -> dict[str, Any]:
    """Merge safe operational settings from root config.yaml into an isolated profile config."""
    merged = copy.deepcopy(profile_cfg) if isinstance(profile_cfg, dict) else {}

    for key in INHERITED_ROOT_KEYS:
        if key in root_cfg and root_cfg[key] is not None:
            merged[key] = copy.deepcopy(root_cfg[key])

    # Guarantee 4-hour inactivity reset policy defaults if absent in root
    sr = merged.setdefault("session_reset", {})
    if isinstance(sr, dict):
        sr.setdefault("mode", "both")
        sr.setdefault("idle_minutes", 240)
        sr.setdefault("at_hour", 4)

    # Expose trusted root & agent-reach skills via external_dirs (fixes /xcute + eliminates symlink security warnings)
    root_skills = root_cfg.get("skills") if isinstance(root_cfg.get("skills"), dict) else {}
    prof_skills = merged.setdefault("skills", {})
    if not isinstance(prof_skills, dict):
        prof_skills = {}
        merged["skills"] = prof_skills
    for sk_key, sk_val in root_skills.items():
        if sk_key != "external_dirs":
            prof_skills.setdefault(sk_key, copy.deepcopy(sk_val))

    desired_dirs: list[str] = []
    for d in ("~/.agents/skills", str(hermes_home / "skills")):
        if d not in desired_dirs:
            desired_dirs.append(d)
    for d in list(root_skills.get("external_dirs") or []) + list(prof_skills.get("external_dirs") or []):
        if isinstance(d, str) and d and d not in desired_dirs:
            desired_dirs.append(d)
    prof_skills["external_dirs"] = desired_dirs

    # Harmonize plugins: enable useful plugins, disable qqbot/weixin bloat without deleting files
    plugins = merged.setdefault("plugins", {})
    if isinstance(plugins, dict):
        if not isinstance(plugins.get("enabled"), list):
            plugins["enabled"] = []
        for pname in PROFILE_ENABLED_PLUGINS:
            ensure_plugin_enabled(merged, pname)
        for pname in DISABLED_BLOAT_PLUGINS:
            ensure_plugin_disabled(merged, pname)

    sanitize_mcp_servers(merged)
    return merged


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
    if not path.exists() and not path.is_symlink():
        return
    backup_dir.mkdir(parents=True, exist_ok=True)
    safe_name = f"{path.name}.bak-{stamp}"
    dest = backup_dir / safe_name
    if path.is_symlink():
        # Preserve symlink metadata without deleting anything
        shutil.move(str(path), str(dest))
    elif path.is_dir():
        shutil.copytree(path, dest, dirs_exist_ok=True)
    else:
        shutil.copy2(path, dest)


def _retire_legacy_health_symlinks(profile_dir: Path, backup_dir: Path, stamp: str) -> list[str]:
    """Move legacy health-specialist/skills/{med-tracker,diet-tracker} symlinks to backups/.

    With skills.external_dirs pointing to trusted ~/.hermes/skills, symlinks inside the profile
    skills dir are redundant and trigger v1.0.7 'outside the trusted skills directory' warnings.
    Zero deletions: symlinks are moved to backups/ rather than unlinked.
    """
    moved: list[str] = []
    prof_skills = profile_dir / "skills"
    if not prof_skills.is_dir():
        return moved
    dest_dir = backup_dir / f"legacy-health-skill-links-{stamp}"
    for skill_name in ("med-tracker", "diet-tracker"):
        link_path = prof_skills / skill_name
        if link_path.is_symlink():
            dest_dir.mkdir(parents=True, exist_ok=True)
            shutil.move(str(link_path), str(dest_dir / skill_name))
            moved.append(skill_name)
    return moved


def _install_health_specialist_bridge(hermes_home: Path, profile_dir: Path, backup_dir: Path, stamp: str) -> list[str]:
    """Attach mtime-reloading non-Tier-0 delegation bridge hook for health-specialist."""
    moved = _retire_legacy_health_symlinks(profile_dir, backup_dir, stamp)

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
        "while binding HERMES_HOME to the canonical default home during execution, and reloads\n"
        'automatically when the underlying handler.py mtime_ns changes."""\n'
        "from __future__ import annotations\n\n"
        "import importlib.util\n"
        "import os\n"
        "from pathlib import Path\n\n"
        'DEFAULT_HOME = str(Path.home() / ".hermes")\n'
        "_LOADED: dict[str, tuple[int, object]] = {}\n\n\n"
        "def _load_default_hook(name: str):\n"
        '    path = Path(DEFAULT_HOME) / "hooks" / name / "handler.py"\n'
        "    if not path.is_file():\n"
        "        return None\n"
        "    mtime_ns = path.stat().st_mtime_ns\n"
        "    cached = _LOADED.get(name)\n"
        "    if cached is not None and cached[0] == mtime_ns:\n"
        "        return cached[1]\n"
        '    prev = os.environ.get("HERMES_HOME")\n'
        '    os.environ["HERMES_HOME"] = DEFAULT_HOME\n'
        "    try:\n"
        '        spec = importlib.util.spec_from_file_location(f"default_bridge_{name}_{mtime_ns}", path)\n'
        "        if spec is None or spec.loader is None:\n"
        "            return None\n"
        "        mod = importlib.util.module_from_spec(spec)\n"
        "        spec.loader.exec_module(mod)\n"
        "        _LOADED[name] = (mtime_ns, mod)\n"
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
    return moved


def _deploy_plugin(repo_root: Path, hermes_home: Path, backup_dir: Path, stamp: str) -> None:
    src = repo_root / "plugins" / "department-router"
    dst = hermes_home / "plugins" / "department-router"
    if dst.exists():
        _backup_file(dst, backup_dir, f"department-router-{stamp}")
    dst.mkdir(parents=True, exist_ok=True)
    for fname in ("plugin.yaml", "__init__.py"):
        shutil.copy2(src / fname, dst / fname)


def _plugin_tree_fingerprint(root: Path) -> list[tuple[str, bytes]]:
    """Deterministic file listing + contents for idempotent plugin sync (ignoring .git/__pycache__)."""
    if not root.is_dir():
        return []
    entries: list[tuple[str, bytes]] = []
    for p in sorted(root.rglob("*")):
        rel_parts = p.relative_to(root).parts
        if ".git" in rel_parts or "__pycache__" in rel_parts or p.suffix == ".pyc":
            continue
        if p.is_file() and not p.is_symlink():
            entries.append((p.relative_to(root).as_posix(), p.read_bytes()))
    return entries


def sync_profile_plugins(
    hermes_home: Path,
    profile_dir: Path,
    profile_name: str,
    backup_dir: Path,
    stamp: str,
) -> list[str]:
    """Copy required root user plugins into an isolated profile's plugins/ dir (zero deletions, no symlinks).

    Hermes v1.0.7 multiplexed profile turns run inside _async_profile_runtime_scope(profile_home),
    where PluginManager scans only bundled plugins plus <profile_dir>/plugins/. Ensuring real
    copies of PROFILE_SYNCED_PLUGINS exist inside every active profile guarantees
    hermes-session-reset-policy and department-router execute for all agents without symlink warnings.
    """
    synced: list[str] = []
    src_plugins_root = hermes_home / "plugins"
    dst_plugins_root = profile_dir / "plugins"
    dst_plugins_root.mkdir(parents=True, exist_ok=True)

    for pname in PROFILE_SYNCED_PLUGINS:
        src_dir = src_plugins_root / pname
        if not src_dir.is_dir() or not (src_dir / "plugin.yaml").is_file():
            continue
        dst_dir = dst_plugins_root / pname
        src_fp = _plugin_tree_fingerprint(src_dir)
        if dst_dir.is_dir() and not dst_dir.is_symlink() and _plugin_tree_fingerprint(dst_dir) == src_fp:
            synced.append(pname)
            continue
        if dst_dir.exists() or dst_dir.is_symlink():
            backup_dir.mkdir(parents=True, exist_ok=True)
            backup_target = backup_dir / f"{profile_name}-plugin-{pname}-{stamp}"
            shutil.move(str(dst_dir), str(backup_target))
        shutil.copytree(
            src_dir,
            dst_dir,
            ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"),
        )
        synced.append(pname)
    return synced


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
        "profiles_config_synced": [],
        "profiles_plugins_synced": {},
        "legacy_symlinks_backed_up": [],
        "routes_count": len(routes),
        "dry_run": dry_run,
    }

    if dry_run:
        return summary

    # 1. Deploy department-router plugin
    _deploy_plugin(repo_root, hermes_home, backup_dir, stamp)

    # 2. Load & harden root config.yaml first so profiles inherit up-to-date settings
    cfg_path = hermes_home / "config.yaml"
    _backup_file(cfg_path, backup_dir, f"config.yaml-dept-routes-{stamp}")
    root_cfg = yaml.safe_load(cfg_path.read_text(encoding="utf-8")) or {}

    # Ensure root session_reset (4h idle + 4am daily) & required plugins, disable qqbot/weixin
    sr = root_cfg.setdefault("session_reset", {})
    if isinstance(sr, dict):
        sr.setdefault("mode", "both")
        sr["idle_minutes"] = int(sr.get("idle_minutes", 240))
        sr.setdefault("at_hour", 4)
    for pname in ROOT_REQUIRED_PLUGINS:
        ensure_plugin_enabled(root_cfg, pname)
    for pname in DISABLED_BLOAT_PLUGINS:
        ensure_plugin_disabled(root_cfg, pname)
    sanitize_mcp_servers(root_cfg)

    gw = root_cfg.setdefault("gateway", {})
    gw["multiplex_profiles"] = True
    existing_routes = gw.get("profile_routes") or []
    preserved = [
        r for r in existing_routes
        if isinstance(r, dict) and not str(r.get("name", "")).startswith(DEPT_ROUTE_PREFIX)
    ]
    gw["profile_routes"] = preserved + routes

    tmp_path = cfg_path.with_suffix(".yaml.tmp")
    tmp_path.write_text(yaml.safe_dump(root_cfg, sort_keys=False, allow_unicode=True), encoding="utf-8")
    tmp_path.replace(cfg_path)

    # 3. Ensure all active native profiles exist, sync SOUL.md & inherit root operational config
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

        prof_cfg_path = prof_dir / "config.yaml"
        if prof_cfg_path.is_file():
            _backup_file(prof_cfg_path, backup_dir, f"{prof_name}-config.yaml-{stamp}")
            prof_cfg = yaml.safe_load(prof_cfg_path.read_text(encoding="utf-8")) or {}
            merged_cfg = apply_profile_inheritance(root_cfg, prof_cfg, hermes_home)
            ptmp = prof_cfg_path.with_suffix(".yaml.tmp")
            ptmp.write_text(yaml.safe_dump(merged_cfg, sort_keys=False, allow_unicode=True), encoding="utf-8")
            ptmp.replace(prof_cfg_path)
            summary["profiles_config_synced"].append(prof_name)

        soul_src = repo_root / "config" / "profiles" / prof_name / "SOUL.md"
        if soul_src.is_file():
            soul_dst = prof_dir / "SOUL.md"
            if soul_dst.is_file():
                _backup_file(soul_dst, backup_dir, f"{prof_name}-SOUL-{stamp}")
            shutil.copy2(soul_src, soul_dst)

        summary["profiles_plugins_synced"][prof_name] = sync_profile_plugins(
            hermes_home, prof_dir, prof_name, backup_dir, stamp
        )

        if dept_id == "health_med":
            moved = _install_health_specialist_bridge(hermes_home, prof_dir, backup_dir, stamp)
            summary["legacy_symlinks_backed_up"].extend(moved)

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
    print(yaml.safe_dump(result, sort_keys=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
