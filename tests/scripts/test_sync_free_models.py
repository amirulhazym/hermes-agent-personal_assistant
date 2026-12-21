from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import scripts.sync_free_models as sfm


def test_is_free_model_entry_detects_suffix_and_zero_cost() -> None:
    assert sfm.is_free_model_entry("nvidia/nemotron-3:free") is True
    assert sfm.is_free_model_entry("deepseek-v4-flash-free") is True
    assert sfm.is_free_model_entry("custom-model", {"pricing": {"prompt": "0", "completion": "0"}}) is True
    assert sfm.is_free_model_entry("gpt-6.2-sol", {"pricing": {"prompt": "0.002", "completion": "0.008"}}) is False


def test_discover_prioritizes_free_before_flash_and_repairs_dead_nous() -> None:
    env_map = {"GMI_API_KEY": "dummy", "OPENROUTER_API_KEY": "dummy"}
    oauth = {"nous": "needs_relogin", "openai-codex": "configured"}

    def fake_probe(url: str, _key: str):
        if "gmi-serving" in url:
            return [
                {"id": "Qwen/Qwen3.8-27B"},
                {"id": "deepseek-ai/deepseek-v4.1-flash-1017"},
            ]
        if "openrouter" in url:
            return [{"id": "nvidia/nemotron-3.5-lightning:free", "pricing": {"prompt": "0", "completion": "0"}}]
        return []

    models, status = sfm.discover_all_models(env_map, oauth, probe_fn=fake_probe, catalog_fn=lambda: {})
    assert status["openrouter"] == "ok:1"
    assert status["gmi"] == "ok:2"
    assert models[0].is_free is True
    assert models[0].model_id == "nvidia/nemotron-3.5-lightning:free"

    aliases = sfm.build_updated_aliases(
        {
            "q4": {"provider": "nous", "model": "qwen/qwen4-max:free"},
            "solar": {"provider": "nous", "model": "upstage/solar-mini-4-5:free"},
        },
        models,
        oauth,
    )
    assert aliases["free-auto"]["model"] == "nvidia/nemotron-3.5-lightning:free"
    assert aliases["q4"]["provider"] == "gmi"
    assert aliases["solar"]["provider"] == "openrouter"
    assert aliases["deepseek-flash"]["model"] == "deepseek-ai/deepseek-v4.1-flash-1017"


def test_inspect_oauth_health_flags_empty_nous_pool(tmp_path: Path) -> None:
    auth_file = tmp_path / "auth.json"
    auth_file.write_text(
        json.dumps({"providers": {"nous": {"token": "x"}, "openai-codex": {"token": "y"}}, "credential_pool": {"nous": [], "openai-codex": [1]}}),
        encoding="utf-8",
    )
    health = sfm.inspect_oauth_health(auth_file)
    assert health["nous"] == "needs_relogin"
    assert health["openai-codex"] == "configured"
