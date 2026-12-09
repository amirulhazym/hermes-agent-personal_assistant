"""TDD contract test for T1.3 root MIT LICENSE and upstream attribution."""
from __future__ import annotations

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
LICENSE_FILE = REPO_ROOT / "LICENSE"


def test_mit_license_exists_with_upstream_attribution():
    assert LICENSE_FILE.is_file(), "Root LICENSE file must exist"
    text = LICENSE_FILE.read_text(encoding="utf-8")
    assert "MIT License" in text
    assert "Amirul Hazim Amrin" in text
    assert "Nous Research" in text
    assert "Permission is hereby granted, free of charge" in text
    assert 'THE SOFTWARE IS PROVIDED "AS IS"' in text
