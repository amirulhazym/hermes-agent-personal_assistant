"""Contract tests for the live Hermes v1.0.7 runtime lock and 4 rebased surgical overlays."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
V107_LOCK = REPO / "docs/reconciliation/hermes-v107-runtime-lock.json"


def test_v107_runtime_lock_and_patch_digests():
    data = json.loads(V107_LOCK.read_text(encoding="utf-8"))
    assert data["official_release_tag"] == "v1.0.7"
    assert data["official_base_sha"] == "364f6582025d4c9c85690e1030924699f175b02d"
    assert len(data["patch_series"]) == 4
    for item in data["patch_series"]:
        p = REPO / item["path"]
        assert p.is_file(), f"Missing v1.0.7 patch: {item['path']}"
        actual = hashlib.sha256(p.read_bytes()).hexdigest()
        assert actual == item["sha256"], f"SHA-256 mismatch for {item['path']}"
