"""Hermetic TDD tests for scripts/health_check.py.

Verifies v1.0.7 WhatsApp bridge Bearer token auth (GET /health and POST /send)
and dynamic Hermes venv site-packages discovery for croniter across Python upgrades.
"""
from __future__ import annotations

import importlib.util
import io
import json
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts" / "health_check.py"


def _load_module():
    spec = importlib.util.spec_from_file_location("health_check_under_test", SCRIPT)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class _FakeResponse:
    def __init__(self, status: int, body: bytes):
        self.status = status
        self._body = body

    def read(self) -> bytes:
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class TestHealthCheckV107(unittest.TestCase):
    def test_discover_venv_site_packages_supports_python314(self):
        mod = _load_module()
        self.assertTrue(
            hasattr(mod, "_discover_venv_site_packages"),
            "health_check must expose _discover_venv_site_packages for dynamic venv discovery",
        )
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            fake_home = Path(td)
            site_314 = fake_home / ".hermes" / "hermes-agent" / "venv" / "lib" / "python3.14" / "site-packages"
            site_314.mkdir(parents=True)
            found = mod._discover_venv_site_packages(fake_home)
            self.assertIn(site_314, found)

    def test_check_gateway_sends_bearer_token_header(self):
        mod = _load_module()
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            hermes_home = Path(td)
            tok_file = hermes_home / "whatsapp" / "session" / ".bridge-token"
            tok_file.parent.mkdir(parents=True)
            bridge_token = "synthetic-bridge-fixture-123"
            tok_file.write_text(bridge_token + "\n", encoding="utf-8")

            captured_reqs = []

            def fake_urlopen(req, timeout=10):
                captured_reqs.append(req)
                return _FakeResponse(200, json.dumps({"status": "connected"}).encode())

            with mock.patch.object(mod, "HERMES_HOME", hermes_home), \
                 mock.patch.object(mod.urllib.request, "urlopen", side_effect=fake_urlopen):
                ok, err = mod.check_gateway(retries=1, delay_sec=0)

            self.assertTrue(ok, f"Expected ok=True, got err={err}")
            self.assertIsNone(err)
            self.assertEqual(len(captured_reqs), 1)
            self.assertEqual(
                captured_reqs[0].get_header("Authorization"),
                f"Bearer {bridge_token}",
            )

    def test_send_whatsapp_sends_bearer_token_header(self):
        mod = _load_module()
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            hermes_home = Path(td)
            tok_file = hermes_home / "whatsapp" / "session" / ".bridge-token"
            tok_file.parent.mkdir(parents=True)
            bridge_token = "synthetic-bridge-fixture-456"
            tok_file.write_text(bridge_token + "\n", encoding="utf-8")

            captured_reqs = []

            def fake_urlopen(req, timeout=10):
                captured_reqs.append(req)
                return _FakeResponse(200, b'{"ok":true}')

            with mock.patch.object(mod, "HERMES_HOME", hermes_home), \
                 mock.patch.object(mod.urllib.request, "urlopen", side_effect=fake_urlopen):
                ok = mod.send_whatsapp("health test")

            self.assertTrue(ok)
            self.assertEqual(len(captured_reqs), 1)
            self.assertEqual(
                captured_reqs[0].get_header("Authorization"),
                f"Bearer {bridge_token}",
            )
            self.assertEqual(
                captured_reqs[0].get_header("Content-type"),
                "application/json",
            )


if __name__ == "__main__":
    unittest.main()
