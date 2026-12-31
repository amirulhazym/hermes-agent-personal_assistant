"""TDD contract tests for v1.0.7 Codex 429 /model error UX overlay patch."""
from __future__ import annotations

import hashlib
import json
import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
LOCK_PATH = REPO_ROOT / "docs" / "reconciliation" / "hermes-v107-runtime-lock.json"
PATCH_PATH = REPO_ROOT / "patches" / "upstream-hermes" / "2027-01-01_v107-codex-rate-limit-model-switch-ux.patch"


class TestCodexModelSwitch429Patch(unittest.TestCase):
    def test_patch_exists_and_is_registered_in_v107_lock(self):
        self.assertTrue(PATCH_PATH.is_file(), f"Missing patch: {PATCH_PATH}")
        lock = json.loads(LOCK_PATH.read_text(encoding="utf-8"))
        entries = [item for item in lock["patch_series"] if item["path"].endswith(PATCH_PATH.name)]
        self.assertEqual(len(entries), 1, "Patch must be registered once in hermes-v107-runtime-lock.json")
        actual_sha = hashlib.sha256(PATCH_PATH.read_bytes()).hexdigest()
        self.assertEqual(entries[0]["sha256"], actual_sha)

    def test_patch_targets_model_switch_and_handles_codex_rate_limited_without_em_dash(self):
        text = PATCH_PATH.read_text(encoding="utf-8")
        self.assertIn("a/hermes_cli/model_switch.py", text)
        self.assertIn("b/hermes_cli/model_switch.py", text)
        self.assertIn("codex_rate_limited", text)
        self.assertIn("credentials are still valid", text.lower())
        self.assertIn("instant", text.lower())
        # Verify added lines contain zero em-dash characters
        for line in text.splitlines():
            if line.startswith("+") and not line.startswith("+++"):
                self.assertNotIn("\u2014", line, f"Em-dash found in added patch line: {line}")

    def test_format_codex_rate_limit_switch_error_behavior(self):
        """Extract and verify the helper function introduced by the patch against real error scenarios."""
        text = PATCH_PATH.read_text(encoding="utf-8")
        added_lines = [
            line[1:]
            for line in text.splitlines()
            if line.startswith("+") and not line.startswith("+++")
        ]
        added_src = "\n".join(added_lines)
        start = added_src.find("def _format_codex_rate_limit_error(")
        self.assertNotEqual(start, -1, "Expected _format_codex_rate_limit_error helper in patch")
        helper_src = added_src[start:]
        from typing import Optional
        ns: dict = {"Optional": Optional}
        exec(helper_src, ns)
        fmt = ns["_format_codex_rate_limit_error"]

        class FakeAuthError(Exception):
            def __init__(self, msg: str, code: str | None = None, retry_after: int | None = None):
                super().__init__(msg)
                self.code = code
                self.retry_after = retry_after

        # Case 1: Codex 429 on Instant model -> must NOT say "is not connected", MUST mention valid creds & Instant app-only
        err_instant = FakeAuthError(
            "Codex provider quota exhausted (429); retry after 7730s. Credentials are still valid.",
            code="codex_rate_limited",
            retry_after=7730,
        )
        msg_instant = fmt("ChatGPT or Codex Subscription", "gpt-6.2-instant", err_instant)
        self.assertIsNotNone(msg_instant)
        self.assertNotIn("is not connected", msg_instant.lower())
        self.assertIn("credentials are still valid", msg_instant.lower())
        self.assertIn("2h 9m", msg_instant)
        self.assertIn("chatgpt", msg_instant.lower())
        self.assertIn("instant", msg_instant.lower())

        # Case 2: Codex 429 on standard Codex model -> no Instant note, still clear cooldown message
        msg_sol = fmt("ChatGPT or Codex Subscription", "gpt-6.2-sol", err_instant)
        self.assertIsNotNone(msg_sol)
        self.assertNotIn("is not connected", msg_sol.lower())
        self.assertNotIn("instant models are only available", msg_sol.lower())
        self.assertIn("2h 9m", msg_sol)

        # Case 3: Genuine missing credential error -> returns None so default "is not connected" path runs
        err_missing = FakeAuthError("No login found", code="not_logged_in")
        self.assertIsNone(fmt("ChatGPT or Codex Subscription", "gpt-6.2-sol", err_missing))


if __name__ == "__main__":
    unittest.main()
