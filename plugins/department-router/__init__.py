"""Fail-closed pre_gateway_dispatch plugin for Hermes Multi-Agent Department Router.

Enforces DepartmentRegistry.resolve_group_jid() on inbound WhatsApp group events
BEFORE gateway admission, dropping sandbox/onboarding/disabled/unknown groups
deterministically without leaking raw JIDs in logs or skip reasons.
"""
from __future__ import annotations

import hashlib
import logging
import os
import sys
from pathlib import Path
from typing import Any, Optional

logger = logging.getLogger(__name__)

_WHATSAPP_PLATFORMS = frozenset({"whatsapp", "whatsapp_cloud"})
_REGISTRY_CACHE: dict[str, tuple[int, Any]] = {}


def _ensure_router_importable() -> None:
    try:
        import router.registry  # noqa: F401
        return
    except ImportError:
        pass
    candidates = [
        os.environ.get("HERMES_SSOT_REPO", ""),
        str(Path(__file__).resolve().parents[2]),
        str(Path.home() / "hermes-agent-personal_assistant-work"),
    ]
    for cand in candidates:
        if cand and (Path(cand) / "router" / "registry.py").is_file():
            if cand not in sys.path:
                sys.path.insert(0, cand)
            return


def _resolve_registry_path() -> Path:
    explicit = os.environ.get("HERMES_DEPARTMENTS_CONFIG", "").strip()
    if explicit:
        return Path(explicit)
    hermes_home = Path(os.environ.get("HERMES_HOME", str(Path.home() / ".hermes")))
    primary = hermes_home / "secrets" / "departments.local.yaml"
    if primary.is_file():
        return primary
    # Fallback when called from inside a routed profile home (~/.hermes/profiles/<name>)
    return Path.home() / ".hermes" / "secrets" / "departments.local.yaml"


def _load_registry() -> Optional[Any]:
    _ensure_router_importable()
    from router.registry import DepartmentRegistry

    cfg_path = _resolve_registry_path()
    if not cfg_path.is_file():
        return None
    try:
        mtime_ns = cfg_path.stat().st_mtime_ns
        key = str(cfg_path)
        cached = _REGISTRY_CACHE.get(key)
        if cached is not None and cached[0] == mtime_ns:
            return cached[1]
        reg = DepartmentRegistry.from_yaml(cfg_path)
        _REGISTRY_CACHE[key] = (mtime_ns, reg)
        return reg
    except Exception as exc:
        logger.error("department-router: failed to load registry: %s", type(exc).__name__)
        return None


def _jid_fingerprint(chat_id: str) -> str:
    return hashlib.sha256(chat_id.encode("utf-8")).hexdigest()[:10]


def _extract_platform(source: Any) -> str:
    plat = getattr(source, "platform", None)
    if plat is None:
        return ""
    val = getattr(plat, "value", plat)
    return str(val or "").strip().lower()


def _is_whatsapp_group(chat_id: str, chat_type: str) -> bool:
    return chat_type == "group" or chat_id.lower().endswith("@g.us")


def handle_pre_gateway_dispatch(event: Any = None, **_kwargs: Any) -> Optional[dict[str, str]]:
    """Fail-closed pre_gateway_dispatch hook for WhatsApp group routing."""
    source = getattr(event, "source", None)
    if source is None:
        return None

    platform = _extract_platform(source)
    if platform not in _WHATSAPP_PLATFORMS:
        return None

    chat_id = str(getattr(source, "chat_id", "") or "").strip()
    chat_type = str(getattr(source, "chat_type", "") or "").strip().lower()
    if not chat_id:
        return None

    is_group = _is_whatsapp_group(chat_id, chat_type)

    registry = _load_registry()
    if registry is None:
        if is_group:
            logger.warning(
                "department-router: fail-closed skip (registry_unavailable) chat_fp=%s",
                _jid_fingerprint(chat_id),
            )
            return {"action": "skip", "reason": "department_router:registry_unavailable"}
        return None

    _ensure_router_importable()
    from router.registry import RoutingDeniedError

    try:
        decision = registry.resolve_group_jid(chat_id)
    except RoutingDeniedError as exc:
        if is_group:
            logger.info(
                "department-router: fail-closed skip reason=%s chat_fp=%s",
                exc.reason,
                _jid_fingerprint(chat_id),
            )
            return {"action": "skip", "reason": f"department_router:{exc.reason}"}
        # Non-group WhatsApp DMs fall through to standard gateway DM authorization
        return None

    dept = decision.department
    logger.info(
        "department-router: allow dept=%s profile=%s ns=%s reg_sha=%s",
        dept.department_id if dept else "unknown",
        dept.specialist_profile if dept else "unknown",
        dept.memory_namespace if dept else "unknown",
        decision.registry_sha256[:12],
    )
    return {"action": "allow"}


def register(ctx: Any) -> None:
    """Register the fail-closed department router hook with Hermes PluginContext."""
    ctx.register_hook("pre_gateway_dispatch", handle_pre_gateway_dispatch)
    logger.info("department-router: registered pre_gateway_dispatch hook.")
