"""TDD regression tests for supplement aliases and SSOT/live parity in med_resolve.py."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
SSOT_RESOLVE = REPO_ROOT / "scripts" / "med_resolve.py"
LIVE_RESOLVE = Path.home() / ".hermes" / "scripts" / "med_resolve.py"

FIXTURE_SCHEDULE = {
    "version": "1.5.0",
    "meds": {
        "A": {
            "drugs": [
                {"drug": "Akurit-2", "drug_id": "akurit_2", "dosage": "4 tablet", "required": True},
                {"drug": "Pyridoxine", "drug_id": "pyridoxine", "dosage": "3 tablet", "required": True},
            ]
        },
        "B": {
            "drugs": [
                {"drug": "Levetiracetam", "drug_id": "levetiracetam_b", "dosage": "500mg (1 tab)", "required": True},
                {"drug": "Dexamethasone", "drug_id": "dexamethasone_1", "dosage": "3mg", "required": True},
            ]
        },
        "C": {
            "drugs": [
                {"drug": "Calcium Carbonate", "drug_id": "calcium", "dosage": "500mg", "required": True},
                {"drug": "Calcitriol", "drug_id": "calcitriol", "dosage": "1 tablet", "required": True},
                {"drug": "Swisse Ultiboost B-Complex", "drug_id": "b_complex", "dosage": "1 tablet", "required": False},
            ]
        },
        "E": {
            "drugs": [
                {"drug": "Levetiracetam", "drug_id": "levetiracetam_e", "dosage": "500mg (1 tab)", "required": True},
            ]
        },
    },
    "extras": [
        {"name": "Pantoprazole", "drug_id": "pantoprazole", "dosage": "40mg", "type": "PRN"},
        {"name": "Magnesium Lysinate Glycinate", "drug_id": "magnesium_lysinate", "dosage": "1 tablet", "supplement": True},
        {"name": "Blackmores Glow Glutathione Plus", "drug_id": "blackmores_glutathione", "dosage": "1 soft capsule", "supplement": True},
        {"name": "BiO-LiFE Bio-Zinc Complex", "drug_id": "biolife_zinc", "dosage": "1 tablet", "supplement": True},
    ],
}


def _load_med_resolve(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    (tmp_path / "med-schedule.json").write_text(json.dumps(FIXTURE_SCHEDULE), encoding="utf-8")
    monkeypatch.setenv("HERMES_HOME", str(tmp_path))
    scripts_dir = str(REPO_ROOT / "scripts")
    if scripts_dir not in sys.path:
        sys.path.insert(0, scripts_dir)
    spec = importlib.util.spec_from_file_location("med_resolve_under_test", SSOT_RESOLVE)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_ssot_and_live_med_resolve_sha256_parity():
    assert SSOT_RESOLVE.is_file(), f"Missing SSOT script: {SSOT_RESOLVE}"
    if not LIVE_RESOLVE.is_file():
        pytest.skip("Live ~/.hermes/scripts/med_resolve.py not present (CI runner)")
    ssot_sha = hashlib.sha256(SSOT_RESOLVE.read_bytes()).hexdigest()
    live_sha = hashlib.sha256(LIVE_RESOLVE.read_bytes()).hexdigest()
    assert ssot_sha == live_sha, f"Drift detected: SSOT={ssot_sha[:12]} vs LIVE={live_sha[:12]}"


@pytest.mark.parametrize(
    ("query", "expected_id"),
    [
        ("gluta", "blackmores_glutathione"),
        ("blackmores", "blackmores_glutathione"),
        ("glutathione", "blackmores_glutathione"),
        ("glow glutathione", "blackmores_glutathione"),
        ("bio-zinc", "biolife_zinc"),
        ("biozinc", "biolife_zinc"),
        ("biolife zinc", "biolife_zinc"),
        ("zinc", "biolife_zinc"),
        ("mag", "magnesium_lysinate"),
        ("magnesium", "magnesium_lysinate"),
    ],
)
def test_supplement_aliases_resolve_to_non_chain_extras(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, query: str, expected_id: str
):
    mod = _load_med_resolve(tmp_path, monkeypatch)
    res = mod.resolve(query)
    assert res.get("ok") is True, f"Failed to resolve {query!r}: {res}"
    assert res.get("drug_id") == expected_id
    assert res.get("slot") == "", f"Supplements must stay non-chain (empty slot), got {res!r}"


def test_core_meds_non_regression(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    mod = _load_med_resolve(tmp_path, monkeypatch)

    letram_e = mod.resolve("letram malam", time_24h="20:26")
    assert letram_e["ok"] is True
    assert letram_e["drug_id"] == "levetiracetam_e"
    assert letram_e["slot"] == "E"

    cc = mod.resolve("cc")
    assert cc["ok"] is True
    assert cc["compound"] is True
    assert cc["slot"] == "C"
    assert cc["all_drug_ids"] == ["calcium", "calcitriol"]

    akurit = mod.resolve("akurit")
    assert akurit["ok"] is True
    assert akurit["drug_id"] == "akurit_2"
    assert akurit["slot"] == "A"
