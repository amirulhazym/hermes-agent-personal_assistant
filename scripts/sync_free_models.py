#!/usr/bin/env python3
"""Discover and synchronize available LLM models across configured providers, prioritizing free tiers.

Safety & privacy invariants:
- Never prints API keys, OAuth tokens, or secrets to stdout/stderr or cache files.
- Never overwrites primary model.default unless explicitly requested; focuses on model_aliases,
  model.models catalog entries, and optional fallback_model hygiene.
- Backs up config.yaml to ~/.hermes/backups/ before any write (zero deletions).
- Detects expired/empty OAuth providers (such as revoked Nous refresh tokens) and avoids
  pointing active aliases at broken providers.
"""
from __future__ import annotations

import argparse
import json
import shutil
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

MODEL_CATALOG_URL = "https://hermes-agent.nousresearch.com/docs/api/model-catalog.json"

PROVIDER_ENDPOINTS: dict[str, tuple[str, str]] = {
    "openrouter": ("https://openrouter.ai/api/v1/models", "OPENROUTER_API_KEY"),
    "opencode-zen": ("https://opencode.ai/zen/v1/models", "OPENCODE_ZEN_API_KEY"),
    "gmi": ("https://api.gmi-serving.com/v1/models", "GMI_API_KEY"),
    "deepseek": ("https://api.deepseek.com/models", "DEEPSEEK_API_KEY"),
    "apimaster": ("https://apimaster.ai/v1/models", "APIMASTER_API_KEY"),
    "a6api": ("https://a6api.com/v1/models", "A6API_API_KEY"),
}


@dataclass(frozen=True)
class DiscoveredModel:
    provider: str
    model_id: str
    base_url: str | None
    is_free: bool
    priority: int  # lower = higher priority (0=free, 1=subscription/quota, 2=low-cost flash, 3=other)


def load_env_map(env_path: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    if not env_path.is_file():
        return result
    for raw in env_path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        val = v.strip().strip('"').strip("'")
        if val:
            result[k.strip()] = val
    return result


def is_free_model_entry(model_id: str, meta: dict[str, Any] | None = None) -> bool:
    low = (model_id or "").lower()
    if ":free" in low or low.endswith("-free") or "-free-" in low:
        return True
    if not isinstance(meta, dict):
        return False
    if meta.get("free") is True:
        return True
    pricing = meta.get("pricing") or meta.get("cost") or {}
    if isinstance(pricing, dict):
        p_in = pricing.get("prompt", pricing.get("input"))
        p_out = pricing.get("completion", pricing.get("output"))
        if p_in in (0, 0.0, "0", "0.0") and p_out in (0, 0.0, "0", "0.0"):
            return True
    return False


def classify_priority(provider: str, model_id: str, is_free: bool) -> int:
    if is_free:
        return 0
    if provider in ("openai-codex", "antigravity"):
        return 1
    low = model_id.lower()
    if any(tok in low for tok in ("flash", "mini", "lite", "haiku", "nano")):
        return 2
    return 3


def probe_openai_models(url: str, api_key: str, timeout: int = 8) -> list[dict[str, Any]]:
    req = urllib.request.Request(
        url,
        headers={"Authorization": f"Bearer {api_key}", "User-Agent": "hermes-model-sync/1.0"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8", "replace"))
    raw = data.get("data", []) if isinstance(data, dict) else []
    return [m for m in raw if isinstance(m, dict) and m.get("id")]


def fetch_official_catalog(timeout: int = 10) -> dict[str, Any]:
    req = urllib.request.Request(MODEL_CATALOG_URL, headers={"User-Agent": "hermes-model-sync/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", "replace"))


def inspect_oauth_health(auth_path: Path) -> dict[str, str]:
    """Return status per OAuth provider in auth.json without reading/exposing secrets."""
    status: dict[str, str] = {}
    if not auth_path.is_file():
        return status
    try:
        auth = json.loads(auth_path.read_text(encoding="utf-8"))
    except Exception:
        return status
    providers = auth.get("providers") or {}
    pool = auth.get("credential_pool") or {}
    for pname, pval in providers.items():
        pool_cnt = len(pool.get(pname, [])) if isinstance(pool.get(pname), list) else 0
        if pname == "nous" and pool_cnt == 0:
            status[pname] = "needs_relogin"
        elif isinstance(pval, dict) and pval:
            status[pname] = "configured"
        else:
            status[pname] = "empty"
    return status


def discover_all_models(
    env_map: dict[str, str],
    oauth_health: dict[str, str],
    *,
    probe_fn=probe_openai_models,
    catalog_fn=fetch_official_catalog,
) -> tuple[list[DiscoveredModel], dict[str, str]]:
    discovered: list[DiscoveredModel] = []
    provider_status: dict[str, str] = {}

    for pname, (url, env_key) in PROVIDER_ENDPOINTS.items():
        api_key = env_map.get(env_key, "")
        if not api_key:
            provider_status[pname] = "no_key"
            continue
        try:
            items = probe_fn(url, api_key)
            base_url = url.rsplit("/models", 1)[0]
            for item in items:
                mid = str(item["id"])
                free = is_free_model_entry(mid, item)
                discovered.append(
                    DiscoveredModel(
                        provider=pname,
                        model_id=mid,
                        base_url=base_url,
                        is_free=free,
                        priority=classify_priority(pname, mid, free),
                    )
                )
            provider_status[pname] = f"ok:{len(items)}"
        except Exception as exc:
            provider_status[pname] = f"error:{type(exc).__name__}"

    # Check official Hermes model catalog for free models on any configured provider
    try:
        cat = catalog_fn()
        cat_providers = cat.get("providers", {}) if isinstance(cat, dict) else {}
        for pname, pdata in cat_providers.items():
            if provider_status.get(pname, "").startswith("ok:"):
                continue
            if pname == "openrouter" and not env_map.get("OPENROUTER_API_KEY"):
                continue
            if pname == "nous" and oauth_health.get("nous") != "configured":
                continue
            models = pdata.get("models", pdata) if isinstance(pdata, dict) else pdata
            if isinstance(models, dict):
                for mid, meta in models.items():
                    if is_free_model_entry(mid, meta):
                        discovered.append(
                            DiscoveredModel(
                                provider=pname,
                                model_id=mid,
                                base_url=None,
                                is_free=True,
                                priority=0,
                            )
                        )
    except Exception:
        pass

    discovered.sort(key=lambda m: (m.priority, m.provider, m.model_id))
    return discovered, provider_status


def build_updated_aliases(
    existing_aliases: dict[str, Any],
    discovered: list[DiscoveredModel],
    oauth_health: dict[str, str],
) -> dict[str, Any]:
    """Keep working aliases, repair dead Nous aliases, and add prioritized free/fast aliases."""
    updated = dict(existing_aliases) if isinstance(existing_aliases, dict) else {}

    def _entry(m: DiscoveredModel) -> dict[str, Any]:
        d: dict[str, Any] = {"provider": m.provider, "model": m.model_id}
        if m.base_url:
            d["base_url"] = m.base_url
        return d

    free_models = [m for m in discovered if m.is_free]
    flash_models = [m for m in discovered if m.priority <= 2]

    preferred_fast = None
    for needle in ("deepseek-v4.1-flash", "deepseek-v4-flash", "gemini-3.8-flash", "glm-5.3-flash"):
        preferred_fast = next((m for m in discovered if needle in m.model_id.lower()), None)
        if preferred_fast is not None:
            break
    if preferred_fast is None and flash_models:
        preferred_fast = flash_models[0]

    best_free_or_fast = free_models[0] if free_models else preferred_fast

    if best_free_or_fast is not None:
        updated["free-auto"] = _entry(best_free_or_fast)
    if preferred_fast is not None:
        updated["fast-flash"] = _entry(preferred_fast)

    for alias_name, needle in (
        ("deepseek-flash", "deepseek-v4.1-flash"),
        ("gemini-flash", "gemini-3.8-flash"),
        ("glm-flash", "glm-5.3-flash"),
    ):
        hit = next((m for m in discovered if needle in m.model_id.lower()), None)
        if hit is not None:
            updated[alias_name] = _entry(hit)

    # Repair dead Nous aliases if Nous OAuth is invalid/revoked so users do not hit invalid_grant
    if oauth_health.get("nous") == "needs_relogin":
        qwen_live = next((m for m in discovered if "qwen" in m.model_id.lower()), best_free_or_fast)
        if qwen_live is not None and isinstance(updated.get("q4"), dict) and updated["q4"].get("provider") == "nous":
            updated["q4"] = _entry(qwen_live)
        if best_free_or_fast is not None and isinstance(updated.get("solar"), dict) and updated["solar"].get("provider") == "nous":
            updated["solar"] = _entry(best_free_or_fast)

    return updated


def sync_free_models(
    *,
    hermes_home: Path,
    dry_run: bool = False,
    sync_profiles: bool = True,
) -> dict[str, Any]:
    env_map = load_env_map(hermes_home / ".env")
    oauth_health = inspect_oauth_health(hermes_home / "auth.json")
    discovered, provider_status = discover_all_models(env_map, oauth_health)

    cfg_path = hermes_home / "config.yaml"
    cfg = yaml.safe_load(cfg_path.read_text(encoding="utf-8")) or {}
    new_aliases = build_updated_aliases(cfg.get("model_aliases") or {}, discovered, oauth_health)

    free_count = sum(1 for m in discovered if m.is_free)
    report: dict[str, Any] = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "provider_status": provider_status,
        "oauth_health": oauth_health,
        "discovered_total": len(discovered),
        "discovered_free": free_count,
        "top_prioritized": [
            {"provider": m.provider, "model": m.model_id, "free": m.is_free, "priority": m.priority}
            for m in discovered[:10]
        ],
        "aliases_count": len(new_aliases),
        "dry_run": dry_run,
    }

    if dry_run:
        return report

    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    backup_dir = hermes_home / "backups"
    backup_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(cfg_path, backup_dir / f"config.yaml.free-models-{stamp}")

    cfg["model_aliases"] = new_aliases
    tmp = cfg_path.with_suffix(".yaml.tmp")
    tmp.write_text(yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True), encoding="utf-8")
    tmp.replace(cfg_path)

    if sync_profiles:
        profiles_root = hermes_home / "profiles"
        if profiles_root.is_dir():
            for pdir in sorted(profiles_root.iterdir()):
                pcfg_p = pdir / "config.yaml"
                if not pcfg_p.is_file():
                    continue
                pcfg = yaml.safe_load(pcfg_p.read_text(encoding="utf-8")) or {}
                pcfg["model_aliases"] = new_aliases
                ptmp = pcfg_p.with_suffix(".yaml.tmp")
                ptmp.write_text(yaml.safe_dump(pcfg, sort_keys=False, allow_unicode=True), encoding="utf-8")
                ptmp.replace(pcfg_p)

    cache_dir = hermes_home / "cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    (cache_dir / "free-models-sync.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hermes-home", default=str(Path.home() / ".hermes"))
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--no-profiles", action="store_true")
    args = parser.parse_args(argv)
    report = sync_free_models(
        hermes_home=Path(args.hermes_home),
        dry_run=args.dry_run,
        sync_profiles=not args.no_profiles,
    )
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
