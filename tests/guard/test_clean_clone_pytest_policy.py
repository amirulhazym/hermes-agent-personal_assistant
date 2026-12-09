"""TDD contract tests for T1.1 clean-clone pytest collection policy and CI gate."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
CONFTEST = REPO_ROOT / "tests" / "conftest.py"
PYTEST_INI = REPO_ROOT / "pytest.ini"
REQ_TEST = REPO_ROOT / "requirements-test.txt"
CI_WORKFLOW = REPO_ROOT / ".github" / "workflows" / "ci.yml"


def test_conftest_declares_explicit_upstream_framework_test_policy():
    text = CONFTEST.read_text(encoding="utf-8")
    assert "UPSTREAM_FRAMEWORK_TEST_PATHS" in text
    assert "pytest_ignore_collect" in text
    assert "--include-framework-tests" in text

    # Import directly and ensure every listed policy path actually exists in repo
    import tests.conftest as conftest_mod

    paths = getattr(conftest_mod, "UPSTREAM_FRAMEWORK_TEST_PATHS", ())
    assert len(paths) >= 8, "Expected explicit list of upstream framework test paths"
    for rel in paths:
        assert (REPO_ROOT / rel).exists(), f"Policy path missing from repo: {rel}"


def test_pytest_ini_registers_framework_and_vps_live_markers():
    text = PYTEST_INI.read_text(encoding="utf-8")
    assert "framework:" in text
    assert "vps_live:" in text


def test_default_collection_succeeds_with_zero_errors():
    res = subprocess.run(
        [sys.executable, "-m", "pytest", "tests", "--collect-only", "-q"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert res.returncode == 0, res.stdout + res.stderr
    assert "tests/guard/test_clean_clone_pytest_policy.py" in res.stdout
    assert "tests/diet/test_diet_integrity.py" in res.stdout
    assert "tests/reconciliation/test_nightly_git_hygiene.py" in res.stdout


def test_requirements_test_declares_minimal_standalone_deps():
    assert REQ_TEST.is_file(), "requirements-test.txt must exist for clean-clone runs"
    lines = [
        line.strip().lower().split("==")[0].split(">=")[0]
        for line in REQ_TEST.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]
    for pkg in ("pytest", "pyyaml", "requests"):
        assert pkg in lines, f"Missing {pkg} in requirements-test.txt"


def test_ci_workflow_runs_standalone_pytest_gate():
    data = yaml.safe_load(CI_WORKFLOW.read_text(encoding="utf-8"))
    jobs = data.get("jobs", {})
    assert "test" in jobs and "guards" in jobs
    assert "pytest" in jobs, "CI workflow must include a standalone pytest job"
    steps_text = "\n".join(str(step.get("run", "")) for step in jobs["pytest"].get("steps", []))
    assert "requirements-test.txt" in steps_text
    assert "pytest tests" in steps_text
