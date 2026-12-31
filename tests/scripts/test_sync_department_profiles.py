"""TDD tests for scripts/sync_department_profiles.py multi-profile plugin sync & session_reset."""
from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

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


def _load_sync_module():
    spec = importlib.util.spec_from_file_location("sync_department_profiles_under_test", SYNC_SCRIPT)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def _write_resolved_registry(target: Path) -> None:
    text = EXAMPLE_CONFIG.read_text(encoding="utf-8")
    for k, v in TEST_ENV.items():
        text = text.replace(f"${{{k}}}", v)
    target.write_text(text, encoding="utf-8")


class TestSyncDepartmentProfilesPluginsAndReset(unittest.TestCase):
    def test_profile_synced_plugins_constant_includes_session_reset_and_router(self):
        mod = _load_sync_module()
        self.assertTrue(hasattr(mod, "PROFILE_SYNCED_PLUGINS"))
        synced = set(mod.PROFILE_SYNCED_PLUGINS)
        self.assertIn("hermes-session-reset-policy", synced)
        self.assertIn("department-router", synced)
        self.assertIn("search-cascade", synced)
        self.assertIn("hybrid-web", synced)
        self.assertIn("department-router", set(mod.PROFILE_ENABLED_PLUGINS))
        self.assertIn("hermes-session-reset-policy", set(mod.PROFILE_ENABLED_PLUGINS))

    def test_sync_live_copies_required_plugins_into_all_8_profiles_without_symlinks_or_git(self):
        mod = _load_sync_module()
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            hermes_home = tmp_path / ".hermes"
            (hermes_home / "plugins").mkdir(parents=True)
            (hermes_home / "secrets").mkdir(parents=True)
            (hermes_home / "skills").mkdir(parents=True)

            # Seed root user plugins including .git and __pycache__ artifacts that must not be copied
            for pname in ("hermes-session-reset-policy", "search-cascade", "hybrid-web"):
                pdir = hermes_home / "plugins" / pname
                (pdir / ".git").mkdir(parents=True)
                (pdir / "__pycache__").mkdir(parents=True)
                (pdir / "plugin.yaml").write_text(f"name: {pname}\nversion: 0.5.0\n", encoding="utf-8")
                (pdir / "__init__.py").write_text(f'PLUGIN = "{pname}"\n', encoding="utf-8")
                (pdir / ".git" / "HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")
                (pdir / "__pycache__" / "junk.pyc").write_bytes(b"pyc")

            # Seed root config.yaml
            root_cfg = {
                "model": {"default": "gpt-6.2-sol", "provider": "openai-codex"},
                "session_reset": {"mode": "both", "idle_minutes": 240, "at_hour": 4},
                "plugins": {"enabled": ["openai-codex"], "disabled": []},
            }
            (hermes_home / "config.yaml").write_text(yaml.safe_dump(root_cfg), encoding="utf-8")

            # Pre-create all 8 active profiles with an older copy of hermes-session-reset-policy on one
            active_profiles = [
                "core-pm",
                "account-expert",
                "system-expert",
                "rnd-specialist",
                "designer-specialist",
                "health-specialist",
                "dev-specialist",
                "researcher-specialist",
            ]
            for prof in active_profiles:
                pdir = hermes_home / "profiles" / prof
                pdir.mkdir(parents=True)
                (pdir / "config.yaml").write_text(
                    yaml.safe_dump({"model": {"default": "gpt-6-luna"}, "plugins": {"enabled": []}}),
                    encoding="utf-8",
                )
            old_srp = hermes_home / "profiles" / "health-specialist" / "plugins" / "hermes-session-reset-policy"
            old_srp.mkdir(parents=True)
            (old_srp / "plugin.yaml").write_text("name: hermes-session-reset-policy\nversion: 0.1.0\n", encoding="utf-8")

            reg_path = hermes_home / "secrets" / "departments.local.yaml"
            _write_resolved_registry(reg_path)

            summary = mod.sync_live(
                registry_path=reg_path,
                hermes_home=hermes_home,
                repo_root=REPO_ROOT,
                hermes_bin="/bin/true",
                dry_run=False,
            )

            self.assertEqual(summary["routes_count"], 8)
            self.assertEqual(len(summary["profiles_plugins_synced"]), 8)

            # Verify every single one of the 8 profiles has real directories (not symlinks) for all synced plugins
            for prof in active_profiles:
                prof_dir = hermes_home / "profiles" / prof
                prof_cfg = yaml.safe_load((prof_dir / "config.yaml").read_text(encoding="utf-8"))
                self.assertEqual(prof_cfg["session_reset"], {"mode": "both", "idle_minutes": 240, "at_hour": 4})
                self.assertIn("hermes-session-reset-policy", prof_cfg["plugins"]["enabled"])
                self.assertIn("department-router", prof_cfg["plugins"]["enabled"])

                for pname in ("hermes-session-reset-policy", "department-router", "search-cascade", "hybrid-web"):
                    dst = prof_dir / "plugins" / pname
                    self.assertTrue(dst.is_dir(), f"{prof} missing plugin dir {pname}")
                    self.assertFalse(dst.is_symlink(), f"{prof} plugin {pname} must not be a symlink")
                    self.assertTrue((dst / "plugin.yaml").is_file(), f"{prof} plugin {pname} missing plugin.yaml")
                    self.assertTrue((dst / "__init__.py").is_file(), f"{prof} plugin {pname} missing __init__.py")
                    self.assertFalse((dst / ".git").exists(), f"{prof} plugin {pname} should exclude .git")
                    self.assertFalse((dst / "__pycache__").exists(), f"{prof} plugin {pname} should exclude __pycache__")

            # Verify backup was preserved for the pre-existing health-specialist plugin copy (zero deletions)
            backups = list((hermes_home / "backups").glob("health-specialist-plugin-hermes-session-reset-policy-*"))
            self.assertTrue(backups, "Expected backup of replaced profile plugin directory")


if __name__ == "__main__":
    unittest.main()
