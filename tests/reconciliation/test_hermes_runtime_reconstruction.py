from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest


REPO = Path(__file__).resolve().parents[2]
LOCK = REPO / "docs/reconciliation/hermes-runtime-source-lock.json"
TREE = REPO / "docs/reconciliation/hermes-runtime-tree-manifest.json"
RECONSTRUCT = REPO / "scripts" / "reconstruct_hermes_runtime.py"
# The live destination is a materialized source tree without Git metadata.
# Use the SSOT's Git object store as the pinned official-base repository.
BASE_REPO = REPO
LIVE_BASE = "29112bef099274229cadff79cdff7bf7b99c4b77"


def run_reconstruct(output: Path) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(REPO)
    return subprocess.run(
        [
            sys.executable,
            str(RECONSTRUCT),
            "--lock",
            str(LOCK),
            "--tree-manifest",
            str(TREE),
            "--base-repo",
            str(BASE_REPO),
            "--output",
            str(output),
            "--validate",
        ],
        cwd=REPO,
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )


def test_runtime_lock_has_one_authoritative_reconstruction_path():
    lock = json.loads(LOCK.read_text(encoding="utf-8"))

    assert lock["schema_version"] == 1
    assert lock["authority"] == "hermes-runtime-reconstruction"
    assert lock["official_repository"] == "https://github.com/NousResearch/hermes-agent.git"
    assert lock["official_base_sha"] == LIVE_BASE
    assert isinstance(lock["patch_series"], list)
    assert [entry["order"] for entry in lock["patch_series"]] == sorted(
        entry["order"] for entry in lock["patch_series"]
    )
    assert lock["runtime_tree_manifest"] == "docs/reconciliation/hermes-runtime-tree-manifest.json"

    reference_paths = {item["path"] for item in lock["non_authoritative_tracked_paths"]}
    assert "hermes_state.py" in reference_paths
    assert "gateway/slash_commands.py" in reference_paths
    assert all(
        item["disposition"] == "reference-only"
        for item in lock["non_authoritative_tracked_paths"]
    )


def test_reconstruction_from_pinned_local_official_commit(tmp_path: Path):
    has_base = subprocess.run(
        ["git", "-C", str(BASE_REPO), "cat-file", "-e", f"{LIVE_BASE}^{{commit}}"],
        capture_output=True,
        check=False,
    ).returncode == 0
    if not has_base:
        pytest.skip(f"Pinned upstream base commit {LIVE_BASE[:10]} not present in standalone clone")
    result = run_reconstruct(tmp_path / "hermes-agent")

    assert result.returncode == 0, result.stdout + result.stderr
    assert "RECONSTRUCTION PASS" in result.stdout
    assert (tmp_path / "hermes-agent" / "gateway" / "session.py").is_file()
    assert (tmp_path / "hermes-agent" / "hermes_state_common.py").is_file()
    assert not (tmp_path / "hermes-agent" / "state.db").exists()


def test_tree_manifest_is_explicit_and_matches_lock():
    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    tree = json.loads(TREE.read_text(encoding="utf-8"))

    assert tree["schema_version"] == 1
    assert tree["base_sha"] == lock["official_base_sha"]
    assert tree["destination_root"] == lock["runtime_destination_root"]
    assert tree["entries"]
    assert all(
        set(entry) == {"source", "destination", "sha256", "mode"}
        for entry in tree["entries"]
    )
    assert len({entry["source"] for entry in tree["entries"]}) == len(tree["entries"])
    assert len({entry["destination"] for entry in tree["entries"]}) == len(tree["entries"])
    assert all(
        entry["destination"].startswith("/home/ubuntu/.hermes/hermes-agent/")
        for entry in tree["entries"]
    )


def test_active_runtime_overlays_are_ordered_and_hash_pinned():
    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    assert lock["official_base_sha"] == "29112bef099274229cadff79cdff7bf7b99c4b77"
    assert lock["patch_series"] == [
        {
            "order": 1,
            "id": "live-runtime-auxiliary-middleware-route",
            "path": "patches/upstream-hermes/2026-08-28_live-auxiliary-middleware-route.patch",
            "sha256": "e6f42cfc76ecf9b8c9c75a665ebe79b7ffc16f708056de3646cef6936b785f41",
            "description": "Existing SSOT overlay: route auxiliary sync completions through llm_execution middleware.",
        },
        {
            "order": 2,
            "id": "live-runtime-goal-resume-counter-reset",
            "path": "patches/upstream-hermes/2026-08-28_live-goal-resume-counter-reset.patch",
            "sha256": "52b0827a7c04fa4e2a7e8247597465af6f2666bc61d437eab78c46bde8981e96",
            "description": "Existing SSOT overlay: reset goal transport/parse failure counters on resume.",
        },
        {
            "order": 3,
            "id": "candidate-runtime-harden-auxiliary-middleware-fail-closed",
            "path": "patches/upstream-hermes/2026-08-28_harden-auxiliary-middleware-fail-closed.patch",
            "sha256": "afa7cfdfc0c73b179543336496097e3193d2e8b3203031dfd9a29aed9d075eb3",
            "description": "Existing candidate hardening overlay: fail closed when auxiliary execution middleware raises.",
        },
        {
            "order": 4,
            "id": "candidate-runtime-bounded-main-turn-auto-continue-v021",
            "path": "patches/upstream-hermes/2026-09-24_bounded-main-turn-auto-continue-v021.patch",
            "sha256": "d034d3ef302d870e24be933b3fe27300d727da506763d9b0644f5a01ab362699",
            "description": "v0.21-compatible rebase of the existing bounded progress-aware main-turn auto-continue overlay.",
        },
        {
            "order": 5,
            "id": "candidate-runtime-profile-routing-fail-closed",
            "path": "patches/upstream-hermes/2026-09-11_profile-routing-fail-closed.patch",
            "sha256": "d9990d2e55bbb7553e6f6563e55a8afb65f805b8078208d9007997d67695234e",
            "description": "Existing profile-routing safety overlay: reject explicit missing or unserved profiles before provider resolution.",
        },
        {
            "order": 6,
            "id": "candidate-runtime-model-provider-refresh-v021-20260924",
            "path": "patches/upstream-hermes/2026-09-24_model_provider_refresh_v021.patch",
            "sha256": "a8b114de926d7b948eb9b5de6238e3c0fab23e490288c8df1767993ce49d111a",
            "description": "Consolidated v0.21 model-provider refresh: Codex GPT-6 fallback, DeepSeek V4.1, OpenCode Zen free-only fail-closed, and shared Telegram/WhatsApp catalog parity.",
        },
        {
            "order": 7,
            "id": "candidate-runtime-opencode-free-compression-recovery-20260927",
            "path": "patches/upstream-hermes/2026-09-27_opencode_free_compression_recovery.patch",
            "sha256": "e6f813333d6054b0255c0425efeaefb4d23e342baa81e79aedca92534e9c4e5c",
            "description": "Fail closed external Hermes chat routing for opencode-free and add focused regression coverage for the restored Antigravity auxiliary middleware path.",
        },
        {
            "order": 8,
            "id": "candidate-runtime-gateway-startup-integrity-b1-20261014",
            "path": "patches/upstream-hermes/2026-10-14_gateway-startup-integrity-b1.patch",
            "sha256": "4ce08d3a83e1309c6ef2ac258ca9bcf25e1e82222caaa9ba6f96775b83502ebd",
            "description": "B1: durable incident-bound deferred SQLite integrity status without gateway startup scan, plus focused regression tests",
        },
        {
            "order": 9,
            "id": "candidate-runtime-dedupe-configured-provider-matches-20261130",
            "path": "patches/upstream-hermes/2026-11-30_dedupe_configured_provider_matches.patch",
            "sha256": "02c62d99787d32c06dcdb94bf3ca5ab23627cbbcfa2f2545f12fa2e84f8c464d",
            "description": "Skip compatibility custom_providers mirror when provider_key already matched in user_providers during /model resolution.",
        },
        {
            "order": 10,
            "id": "candidate-runtime-whatsapp-bridge-live-wa-version-and-keepalive-20261201",
            "path": "patches/upstream-hermes/2026-12-01_whatsapp-bridge-live-wa-version-and-keepalive.patch",
            "sha256": "470396621605c32386f42bb8d1eac92ed9befaf0860eab3b9df6c6a3a636080e",
            "description": "Use live fetchLatestWaWebVersion with isLatest guard, Browsers.ubuntu(Chrome) identity, keepAliveIntervalMs=25000, graceful SIGTERM/SIGINT shutdown, and reconnect unit test.",
        },
        {
            "order": 11,
            "id": "candidate-runtime-whatsapp-bridge-reconnect-single-flight-and-version-pin-20261202",
            "path": "patches/upstream-hermes/2026-12-02_whatsapp-bridge-reconnect-single-flight-and-version-pin.patch",
            "sha256": "09352931b172959d281753b1be44e4cfd697e1c76c1fea74e3f5dcc9b6d7002a",
            "description": "Single-flight reconnect mutex with capped exponential backoff/jitter, old-socket teardown with generation guard, and process-lifetime WA Web version pin refreshed only on 405.",
        },
        {
            "order": 12,
            "id": "candidate-runtime-whatsapp-bridge-baileys-701-20261204",
            "path": "patches/upstream-hermes/2026-12-04_whatsapp-bridge-baileys-701.patch",
            "sha256": "4fdf9af63ad0013ba917b0023c9144b1fea62451e026a1f7ef43d1cdf0fbfde5",
            "description": "Pin @whiskeysockets/baileys from 7.0.0-rc13 to stable 7.0.1 in scripts/whatsapp-bridge/package.json and package-lock.json.",
        },
        {
            "order": 13,
            "id": "candidate-runtime-whatsapp-bridge-persist-wa-version-on-disk-20261206",
            "path": "patches/upstream-hermes/2026-12-06_whatsapp-bridge-persist-wa-version-on-disk.patch",
            "sha256": "9e30c0b0898ea9a37049d1330c12b3b21b5e8098df500879aa748da7720dfdd0",
            "description": "Persist pinned WA Web version to SESSION_DIR/wa-version.json across gateway restarts; clear and refresh only on 405 or fresh session directory.",
        },
    ]


def test_historical_overlays_are_retained_as_source_only():
    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    historical = {item["path"] for item in lock["historical_source_only_overlays"]}
    assert historical == {
        "patches/upstream-hermes/2026-08-19_pr85505-reset-boundary.patch",
        "patches/upstream-hermes/2026-08-19_c3-unbounded-cycle-safe-lineage.patch",
        "patches/upstream-hermes/2026-08-19_c4-shared-session-identity.patch",
        "patches/upstream-hermes/2026-08-28_live-core-usage-and-billing-route.patch",
        "patches/upstream-hermes/2026-09-05_bounded-main-turn-auto-continue.patch",
        "patches/upstream-hermes/2026-09-23_codex_gpt6_fallback.patch",
        "patches/upstream-hermes/2026-09-23_deepseek_v41_refresh.patch",
        "patches/upstream-hermes/2026-09-23_opencode_zen_free_only.patch",
        "patches/upstream-hermes/2026-09-24_shared_model_catalog_integration.patch",
        "patches/upstream-hermes/2026-09-24_live_model_surface_reconciliation.patch",
    }
