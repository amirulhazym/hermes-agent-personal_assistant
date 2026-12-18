"""Fail-closed pre-prompt department registry for Hermes Multi-Agent Router (Slice v1).

Resolves an incoming messaging group identifier to an isolated DepartmentConfig
BEFORE prompt or session construction, and resolves stable department aliases
(never raw WhatsApp JIDs) for cross-department handoffs.
"""
from __future__ import annotations

import hashlib
import os
import re
from pathlib import Path
from typing import Literal, Mapping

import yaml
from pydantic import BaseModel, ConfigDict, Field, field_validator

ENV_PLACEHOLDER_RE = re.compile(r"^\$\{([A-Z0-9_]+)\}$")
RAW_JID_PATTERN = re.compile(r"(@g\.us|@s\.whatsapp\.net|@lid|\b1203634\d+\b)", re.IGNORECASE)


class RoutingDeniedError(PermissionError):
    """Raised whenever inbound routing or alias resolution fails closed."""

    def __init__(self, reason: str, detail: str = "") -> None:
        self.reason = reason
        self.detail = detail
        msg = f"{reason}: {detail}" if detail else reason
        super().__init__(msg)


def contains_raw_jid(value: str) -> bool:
    """Return True if a string contains a raw WhatsApp JID/LID token."""
    return bool(RAW_JID_PATTERN.search(value))


class DepartmentConfig(BaseModel):
    """Canonical configuration for a single isolated department or sandbox."""

    model_config = ConfigDict(frozen=True)

    department_id: str = Field(min_length=1)
    display_name: str = Field(min_length=1)
    whatsapp_group_jid: str = Field(min_length=1)
    status: Literal["active", "sandbox", "disabled", "onboarding"]
    specialist_profile: str = Field(min_length=1)
    aliases: tuple[str, ...] = ()
    memory_namespace: str = Field(min_length=1)
    workspace_root: str = Field(min_length=1)
    allowed_target_departments: tuple[str, ...] = ()
    approval_policy: str = Field(min_length=1)
    max_handoff_depth: int = Field(default=2, ge=0, le=2)

    @field_validator("aliases")
    @classmethod
    def _validate_aliases(cls, aliases: tuple[str, ...]) -> tuple[str, ...]:
        cleaned: list[str] = []
        for alias in aliases:
            token = alias.strip().lower()
            if not token.startswith("@"):
                raise ValueError(f"alias must start with '@': {alias!r}")
            if contains_raw_jid(token):
                raise ValueError(f"raw_jid_forbidden in alias: {alias!r}")
            cleaned.append(token)
        return tuple(cleaned)


class RoutingDecision(BaseModel):
    """Deterministic result of pre-prompt group_jid resolution."""

    model_config = ConfigDict(frozen=True)

    allowed: bool
    department: DepartmentConfig | None = None
    reason: str = "ok"
    registry_sha256: str


class DepartmentRegistry:
    """Immutable, fail-closed department registry loaded from YAML."""

    def __init__(
        self,
        *,
        schema_version: str,
        config_sha256: str,
        departments: dict[str, DepartmentConfig],
    ) -> None:
        self.schema_version = schema_version
        self.config_sha256 = config_sha256
        self._by_id: dict[str, DepartmentConfig] = dict(departments)
        self._by_jid: dict[str, DepartmentConfig] = {}
        self._by_alias: dict[str, DepartmentConfig] = {}

        for dept in departments.values():
            if dept.whatsapp_group_jid in self._by_jid:
                raise RoutingDeniedError(
                    "duplicate_group_jid",
                    f"Duplicate group mapping detected for department {dept.department_id}",
                )
            self._by_jid[dept.whatsapp_group_jid] = dept
            for alias in dept.aliases:
                if alias in self._by_alias:
                    raise RoutingDeniedError("duplicate_alias", f"Duplicate alias {alias}")
                self._by_alias[alias] = dept

    @classmethod
    def from_yaml(
        cls,
        path: str | Path,
        *,
        env: Mapping[str, str] | None = None,
    ) -> "DepartmentRegistry":
        cfg_path = Path(path)
        raw_bytes = cfg_path.read_bytes()
        config_sha256 = hashlib.sha256(raw_bytes).hexdigest()
        data = yaml.safe_load(raw_bytes.decode("utf-8"))
        if not isinstance(data, dict) or "departments" not in data:
            raise RoutingDeniedError("invalid_registry_schema", "Missing top-level 'departments'")

        env_map = os.environ if env is None else env
        schema_version = str(data.get("schema_version", "1.0"))
        raw_depts = data["departments"]
        if not isinstance(raw_depts, dict) or not raw_depts:
            raise RoutingDeniedError("invalid_registry_schema", "'departments' must be non-empty")

        departments: dict[str, DepartmentConfig] = {}
        for dept_id, entry in raw_depts.items():
            if not isinstance(entry, dict):
                raise RoutingDeniedError("invalid_registry_schema", f"Department {dept_id} must be a mapping")
            raw_jid = str(entry.get("whatsapp_group_jid", "")).strip()
            resolved_jid = cls._resolve_env_placeholder(raw_jid, env_map, dept_id)
            dept = DepartmentConfig(
                department_id=str(dept_id),
                display_name=str(entry["display_name"]),
                whatsapp_group_jid=resolved_jid,
                status=entry["status"],
                specialist_profile=str(entry["specialist_profile"]),
                aliases=tuple(entry.get("aliases") or ()),
                memory_namespace=str(entry["memory_namespace"]),
                workspace_root=str(entry["workspace_root"]),
                allowed_target_departments=tuple(entry.get("allowed_target_departments") or ()),
                approval_policy=str(entry["approval_policy"]),
                max_handoff_depth=int(entry.get("max_handoff_depth", 2)),
            )
            departments[dept.department_id] = dept

        return cls(
            schema_version=schema_version,
            config_sha256=config_sha256,
            departments=departments,
        )

    @staticmethod
    def _resolve_env_placeholder(raw: str, env_map: Mapping[str, str], dept_id: str) -> str:
        if not raw:
            raise RoutingDeniedError("unresolved_env_placeholder", f"Empty JID for {dept_id}")
        match = ENV_PLACEHOLDER_RE.fullmatch(raw)
        if match:
            var_name = match.group(1)
            val = env_map.get(var_name, "").strip()
            if not val:
                raise RoutingDeniedError(
                    "unresolved_env_placeholder",
                    f"Environment variable {var_name} is unset for department {dept_id}",
                )
            return val
        return raw

    @property
    def active_department_ids(self) -> tuple[str, ...]:
        return tuple(
            dept_id for dept_id, dept in self._by_id.items() if dept.status == "active"
        )

    def get_department(self, department_id: str) -> DepartmentConfig:
        dept = self._by_id.get(department_id)
        if dept is None:
            raise RoutingDeniedError("unknown_department_id", department_id)
        return dept

    def resolve_group_jid(self, group_jid: str) -> RoutingDecision:
        """Resolve an inbound group JID to an active department, failing closed otherwise."""
        key = (group_jid or "").strip()
        if not key:
            raise RoutingDeniedError("unknown_group_jid", "empty group_jid")
        dept = self._by_jid.get(key)
        if dept is None:
            raise RoutingDeniedError("unknown_group_jid", "unmapped group identifier")
        if dept.status != "active":
            raise RoutingDeniedError(
                "department_not_active",
                f"department {dept.department_id} has status={dept.status}",
            )
        return RoutingDecision(
            allowed=True,
            department=dept,
            reason="ok",
            registry_sha256=self.config_sha256,
        )

    def resolve_alias(self, alias: str) -> DepartmentConfig:
        """Resolve a stable department alias (e.g. '@system-agent'), forbidding raw JIDs."""
        token = (alias or "").strip()
        if contains_raw_jid(token):
            raise RoutingDeniedError("raw_jid_forbidden", "Raw JIDs cannot be used as aliases")
        normalized = token.lower()
        dept = self._by_alias.get(normalized)
        if dept is None:
            raise RoutingDeniedError("unknown_alias", alias)
        if dept.status != "active":
            raise RoutingDeniedError(
                "department_not_active",
                f"department {dept.department_id} has status={dept.status}",
            )
        return dept


    def is_onboarding_group(self, group_jid: str) -> bool:
        """Return True if group_jid is explicitly marked status='onboarding' or unmapped."""
        key = (group_jid or "").strip()
        if not key:
            return False
        dept = self._by_jid.get(key)
        return dept is None or dept.status == "onboarding"
