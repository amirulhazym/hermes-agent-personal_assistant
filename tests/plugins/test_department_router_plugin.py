"""TDD unit & negative security tests for plugins/department-router and scripts/sync_department_profiles.py.

Verifies fail-closed pre_gateway_dispatch routing for WhatsApp groups using router.registry.DepartmentRegistry,
zero raw JID leakage in logs/reasons, non-WhatsApp passthrough, and active-only profile_routes generation.
"""
from __future__ import annotations

import importlib.util
import logging
import sys
import tempfile
import unittest
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from router.registry import DepartmentRegistry, contains_raw_jid

PLUGIN_INIT = REPO_ROOT / "plugins" / "department-router" / "__init__.py"
SYNC_SCRIPT = REPO_ROOT / "scripts" / "sync_department_profiles.py"
EXAMPLE_CONFIG = REPO_ROOT / "config" / "departments.example.yaml"

TEST_ENV = {
    "JID_CORE_PM": "synthetic-core-pm@lid",
    "JID_ACCOUNT": "synthetic-group-account@g.us",
    "JID_HERMES_SYSTEM": "synthetic-group-system@g.us",
    "JID_RND_AI": "synthetic-group-rnd@g.us",
    "JID_DESIGNER": "synthetic-group-designer@g.us",
    "JID_HEALTH_MED": "synthetic-group-health@g.us",
    "JID_DEV_ISSUES": "synthetic-group-dev@g.us",
    "JID_RESEARCHER": "synthetic-group-researcher@g.us",
    "JID_SANDBOX": "synthetic-group-sandbox@g.us",
    "JID_ONBOARDING_EXAMPLE": "synthetic-group-onboarding@g.us",
}

# Unmapped direct-message JID domain, kept as a separate constant so the test
# fixture is assembled at runtime (no literal address-shaped value in source).
WA_DM_DOMAIN = "s.whatsapp.net"
UNMAPPED_DM_JID = f"synthetic-dm-unmapped@{WA_DM_DOMAIN}"


class _Platform(Enum):
    WHATSAPP = "whatsapp"
    TELEGRAM = "telegram"
    LOCAL = "local"


@dataclass
class _FakeSource:
    platform: _Platform
    chat_id: str
    chat_type: str = "group"
    user_id: str = "owner-1"


@dataclass
class _FakeEvent:
    source: _FakeSource
    text: str = "ping"


def _load_module(path: Path, name: str):
    if not path.is_file():
        raise FileNotFoundError(f"Expected module not found: {path}")
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _write_resolved_yaml(target: Path) -> None:
    raw = EXAMPLE_CONFIG.read_text(encoding="utf-8")
    for key, val in TEST_ENV.items():
        raw = raw.replace(f"${{{key}}}", val)
    target.write_text(raw, encoding="utf-8")


class TestDepartmentRouterPlugin(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.cfg_path = Path(self._tmp.name) / "departments.local.yaml"
        _write_resolved_yaml(self.cfg_path)

    def tearDown(self):
        self._tmp.cleanup()

    def test_plugin_registers_pre_gateway_dispatch_hook(self):
        mod = _load_module(PLUGIN_INIT, "dept_router_plugin_test")
        registered = []
        ctx = SimpleNamespace(register_hook=lambda name, fn: registered.append((name, fn)))
        mod.register(ctx)
        self.assertEqual(len(registered), 1)
        self.assertEqual(registered[0][0], "pre_gateway_dispatch")
        self.assertTrue(callable(registered[0][1]))

    def test_active_whatsapp_group_is_allowed(self):
        mod = _load_module(PLUGIN_INIT, "dept_router_plugin_test")
        ev = _FakeEvent(_FakeSource(_Platform.WHATSAPP, TEST_ENV["JID_ACCOUNT"], "group"))
        with mock.patch.dict("os.environ", {"HERMES_DEPARTMENTS_CONFIG": str(self.cfg_path)}):
            res = mod.handle_pre_gateway_dispatch(event=ev)
        self.assertEqual(res, {"action": "allow"})

    def test_sandbox_whatsapp_group_fails_closed_skip_without_raw_jid(self):
        mod = _load_module(PLUGIN_INIT, "dept_router_plugin_test")
        ev = _FakeEvent(_FakeSource(_Platform.WHATSAPP, TEST_ENV["JID_SANDBOX"], "group"))
        with self.assertLogs(mod.logger.name, level=logging.INFO) as cm, \
             mock.patch.dict("os.environ", {"HERMES_DEPARTMENTS_CONFIG": str(self.cfg_path)}):
            res = mod.handle_pre_gateway_dispatch(event=ev)
        self.assertIsInstance(res, dict)
        self.assertEqual(res.get("action"), "skip")
        self.assertIn("department_not_active", res.get("reason", ""))
        self.assertFalse(contains_raw_jid(res.get("reason", "")))
        for line in cm.output:
            self.assertFalse(contains_raw_jid(line), f"Raw JID leaked in log: {line}")

    def test_onboarding_and_unknown_whatsapp_groups_fail_closed(self):
        mod = _load_module(PLUGIN_INIT, "dept_router_plugin_test")
        for jid, expected_reason in [
            (TEST_ENV["JID_ONBOARDING_EXAMPLE"], "department_not_active"),
            ("synthetic-group-unknown@g.us", "unknown_group_jid"),
        ]:
            ev = _FakeEvent(_FakeSource(_Platform.WHATSAPP, jid, "group"))
            with mock.patch.dict("os.environ", {"HERMES_DEPARTMENTS_CONFIG": str(self.cfg_path)}):
                res = mod.handle_pre_gateway_dispatch(event=ev)
            self.assertEqual(res.get("action"), "skip")
            self.assertIn(expected_reason, res.get("reason", ""))
            self.assertFalse(contains_raw_jid(res.get("reason", "")))

    def test_non_whatsapp_platforms_pass_through(self):
        mod = _load_module(PLUGIN_INIT, "dept_router_plugin_test")
        ev = _FakeEvent(_FakeSource(_Platform.TELEGRAM, "-1001234567890", "group"))
        with mock.patch.dict("os.environ", {"HERMES_DEPARTMENTS_CONFIG": str(self.cfg_path)}):
            res = mod.handle_pre_gateway_dispatch(event=ev)
        self.assertIsNone(res)

    def test_whatsapp_dm_is_never_dropped_by_group_gate(self):
        mod = _load_module(PLUGIN_INIT, "dept_router_plugin_test")
        mapped_dm = _FakeEvent(_FakeSource(_Platform.WHATSAPP, TEST_ENV["JID_CORE_PM"], "dm"))
        unmapped_dm = _FakeEvent(_FakeSource(_Platform.WHATSAPP, UNMAPPED_DM_JID, "dm"))
        with mock.patch.dict("os.environ", {"HERMES_DEPARTMENTS_CONFIG": str(self.cfg_path)}):
            res_mapped = mod.handle_pre_gateway_dispatch(event=mapped_dm)
            res_unmapped = mod.handle_pre_gateway_dispatch(event=unmapped_dm)
        self.assertEqual(res_mapped, {"action": "allow"})
        self.assertIsNone(res_unmapped)

    def test_missing_registry_file_fails_closed_on_groups(self):
        mod = _load_module(PLUGIN_INIT, "dept_router_plugin_test")
        ev = _FakeEvent(_FakeSource(_Platform.WHATSAPP, TEST_ENV["JID_ACCOUNT"], "group"))
        missing = Path(self._tmp.name) / "does-not-exist.yaml"
        with mock.patch.dict("os.environ", {"HERMES_DEPARTMENTS_CONFIG": str(missing)}):
            res = mod.handle_pre_gateway_dispatch(event=ev)
        self.assertEqual(res.get("action"), "skip")
        self.assertIn("registry_unavailable", res.get("reason", ""))


class TestSyncDepartmentProfiles(unittest.TestCase):
    def test_build_profile_routes_includes_only_active_departments(self):
        mod = _load_module(SYNC_SCRIPT, "sync_dept_profiles_test")
        registry = DepartmentRegistry.from_yaml(EXAMPLE_CONFIG, env=TEST_ENV)
        routes = mod.build_profile_routes(registry)
        profiles = {r["profile"] for r in routes}
        names = {r["name"] for r in routes}
        self.assertEqual(len(routes), 8)
        self.assertEqual(
            profiles,
            {
                "core-pm",
                "account-expert",
                "system-expert",
                "rnd-specialist",
                "designer-specialist",
                "health-specialist",
                "dev-specialist",
                "researcher-specialist",
            },
        )
        self.assertNotIn("sandbox", profiles)
        self.assertNotIn("onboarding-gate", profiles)
        self.assertIn("dept-account_finance", names)
        for route in routes:
            self.assertEqual(route["platform"], "whatsapp")
            self.assertTrue(route["enabled"])
            self.assertTrue(route["chat_id"])


    def test_ensure_plugin_enabled_adds_department_router_to_allowlist(self):
        mod = _load_module(SYNC_SCRIPT, "sync_dept_profiles_test")
        cfg = {"plugins": {"enabled": ["git-workflow-guard"], "disabled": ["department-router"]}}
        changed = mod.ensure_plugin_enabled(cfg, "department-router")
        self.assertTrue(changed)
        self.assertIn("department-router", cfg["plugins"]["enabled"])
        self.assertNotIn("department-router", cfg["plugins"]["disabled"])
        self.assertEqual(
            cfg["plugins"]["entries"]["department-router"],
            {"allow_tool_override": False},
        )


if __name__ == "__main__":
    unittest.main()


def test_apply_profile_inheritance_and_bloat_disable(tmp_path: Path) -> None:
    import scripts.sync_department_profiles as sdp

    hermes_home = tmp_path / ".hermes"
    (hermes_home / "skills").mkdir(parents=True)
    root_cfg = {
        "command_allowlist": ["python3 /home/ubuntu/.hermes/scripts/med_confirm.py", "git status"],
        "session_reset": {"mode": "both", "idle_minutes": 240, "at_hour": 4},
        "skills": {"external_dirs": ["~/.agents/skills"], "template_vars": True},
        "model_aliases": {"free-auto": {"provider": "gmi", "model": "deepseek-ai/deepseek-v4.1-flash-1017"}},
    }
    prof_cfg = {
        "command_allowlist": ["execute_code"],
        "plugins": {"enabled": ["qqbot", "weixin", "google"]},
    }
    merged = sdp.apply_profile_inheritance(root_cfg, prof_cfg, hermes_home)
    assert len(merged["command_allowlist"]) == 2
    assert merged["session_reset"]["idle_minutes"] == 240
    assert str(hermes_home / "skills") in merged["skills"]["external_dirs"]
    assert "~/.agents/skills" in merged["skills"]["external_dirs"]
    assert "hermes-session-reset-policy" in merged["plugins"]["enabled"]
    assert "search-cascade" in merged["plugins"]["enabled"]
    assert "qqbot" not in merged["plugins"]["enabled"]
    assert "weixin" not in merged["plugins"]["enabled"]
    assert "qqbot" in merged["plugins"]["disabled"]
    assert "weixin" in merged["plugins"]["disabled"]
    assert merged["model_aliases"]["free-auto"]["provider"] == "gmi"


def test_retire_legacy_health_symlinks_moves_without_deleting(tmp_path: Path) -> None:
    import scripts.sync_department_profiles as sdp

    hermes_home = tmp_path / ".hermes"
    target = hermes_home / "skills" / "med-tracker"
    target.mkdir(parents=True)
    prof_dir = hermes_home / "profiles" / "health-specialist"
    (prof_dir / "skills").mkdir(parents=True)
    link = prof_dir / "skills" / "med-tracker"
    link.symlink_to(target)

    backup_dir = hermes_home / "backups"
    moved = sdp._retire_legacy_health_symlinks(prof_dir, backup_dir, "20261221")
    assert moved == ["med-tracker"]
    assert not link.exists() and not link.is_symlink()
    assert (backup_dir / "legacy-health-skill-links-20261221" / "med-tracker").is_symlink()


def test_apply_profile_inheritance_and_bloat_disable(tmp_path: Path) -> None:
    import scripts.sync_department_profiles as sdp

    hermes_home = tmp_path / ".hermes"
    (hermes_home / "skills").mkdir(parents=True)
    root_cfg = {
        "command_allowlist": ["python3 /home/ubuntu/.hermes/scripts/med_confirm.py", "git status"],
        "session_reset": {"mode": "both", "idle_minutes": 240, "at_hour": 4},
        "skills": {"external_dirs": ["~/.agents/skills"], "template_vars": True},
        "model_aliases": {"free-auto": {"provider": "gmi", "model": "deepseek-ai/deepseek-v4.1-flash-1017"}},
        "mcp_servers": {"tavily": {"url": "https://mcp.tavily.com/mcp/", "connect_timeout": 30, "timeout": 120}},
    }
    prof_cfg = {
        "command_allowlist": ["execute_code"],
        "plugins": {"enabled": ["qqbot", "weixin", "google"]},
        "mcp_servers": {"tavily": {"url": "https://mcp.tavily.com/mcp/", "connect_timeout": 30, "timeout": 120}},
    }
    merged = sdp.apply_profile_inheritance(root_cfg, prof_cfg, hermes_home)
    assert len(merged["command_allowlist"]) == 2
    assert merged["session_reset"]["idle_minutes"] == 240
    assert str(hermes_home / "skills") in merged["skills"]["external_dirs"]
    assert "~/.agents/skills" in merged["skills"]["external_dirs"]
    assert "hermes-session-reset-policy" in merged["plugins"]["enabled"]
    assert "search-cascade" in merged["plugins"]["enabled"]
    assert "qqbot" not in merged["plugins"]["enabled"]
    assert "weixin" not in merged["plugins"]["enabled"]
    assert "qqbot" in merged["plugins"]["disabled"]
    assert "weixin" in merged["plugins"]["disabled"]
    assert "connect_timeout" not in merged["mcp_servers"]["tavily"]
    assert merged["model_aliases"]["free-auto"]["provider"] == "gmi"


def test_retire_legacy_health_symlinks_moves_without_deleting(tmp_path: Path) -> None:
    import scripts.sync_department_profiles as sdp

    hermes_home = tmp_path / ".hermes"
    target = hermes_home / "skills" / "med-tracker"
    target.mkdir(parents=True)
    prof_dir = hermes_home / "profiles" / "health-specialist"
    (prof_dir / "skills").mkdir(parents=True)
    link = prof_dir / "skills" / "med-tracker"
    link.symlink_to(target)

    backup_dir = hermes_home / "backups"
    moved = sdp._retire_legacy_health_symlinks(prof_dir, backup_dir, "20261221")
    assert moved == ["med-tracker"]
    assert not link.exists() and not link.is_symlink()
    assert (backup_dir / "legacy-health-skill-links-20261221" / "med-tracker").is_symlink()
