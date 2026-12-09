"""Deterministic cross-department handoff broker for Hermes Multi-Agent Router (Slice v1).

Enforces:
- Zero Raw JID Rule across target aliases and arbitrarily nested payload values
- No self-invocation (origin_department_id != target_department_id)
- Loop depth cap (1 <= depth <= 2)
- Explicit allowed_target_departments graph
- Deterministic sha256(source_message_id|origin|target|action) idempotency (restart-safe)
- Owner approval gate (blocked_awaiting_owner_approval) for external_write / prod_change actions
- Atomic JSON acknowledgement persistence inside target workspace_root/acks/
"""
from __future__ import annotations

import hashlib
import json
import os
import tempfile
import uuid
from datetime import datetime, timedelta, timezone
from enum import Enum
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

from router.registry import DepartmentConfig, DepartmentRegistry, RoutingDeniedError, contains_raw_jid

SENSITIVE_ACTIONS = frozenset({"external_write", "prod_change", "deploy", "delete"})


class HandoffPolicyError(PermissionError):
    """Raised when a cross-department handoff violates a deterministic policy invariant."""

    def __init__(self, reason: str, detail: str = "") -> None:
        self.reason = reason
        self.detail = detail
        msg = f"{reason}: {detail}" if detail else reason
        super().__init__(msg)


class HandoffStatus(str, Enum):
    REQUESTED = "requested"
    ACCEPTED = "accepted"
    WORKING = "working"
    COMPLETED = "completed"
    REJECTED = "rejected"
    BLOCKED_AWAITING_OWNER_APPROVAL = "blocked_awaiting_owner_approval"
    EXPIRED = "expired"


class ApprovalState(str, Enum):
    NOT_REQUIRED = "not_required"
    PENDING_OWNER_APPROVAL = "pending_owner_approval"
    APPROVED = "approved"
    REJECTED = "rejected"


def compute_idempotency_key(
    source_message_id: str,
    origin_department_id: str,
    target_department_id: str,
    action: str,
) -> str:
    """Compute deterministic SHA-256 idempotency key for retry-safe handoff deduplication."""
    material = f"{source_message_id}|{origin_department_id}|{target_department_id}|{action}"
    return hashlib.sha256(material.encode("utf-8")).hexdigest()


def _assert_no_raw_jid_recursive(obj: Any, field_path: str = "payload") -> None:
    if isinstance(obj, str):
        if contains_raw_jid(obj):
            raise ValueError(f"raw_jid_forbidden in {field_path}")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            _assert_no_raw_jid_recursive(str(k), f"{field_path}.<key>")
            _assert_no_raw_jid_recursive(v, f"{field_path}.{k}")
    elif isinstance(obj, (list, tuple, set)):
        for idx, item in enumerate(obj):
            _assert_no_raw_jid_recursive(item, f"{field_path}[{idx}]")


class HandoffRequest(BaseModel):
    """Validated cross-department handoff request submitted by a human or specialist."""

    model_config = ConfigDict(frozen=True)

    source_message_id: str = Field(min_length=1)
    origin_department_id: str = Field(min_length=1)
    target_alias: str = Field(min_length=1)
    requester_actor_id: str = Field(min_length=1)
    purpose: str = Field(min_length=1, max_length=500)
    action: str = Field(min_length=1, max_length=120)
    payload: dict[str, Any] = Field(default_factory=dict)
    depth: int = Field(default=1, ge=1, le=2)
    expires_at: datetime | None = None

    @field_validator("target_alias")
    @classmethod
    def _validate_target_alias(cls, v: str) -> str:
        token = v.strip()
        if contains_raw_jid(token):
            raise ValueError("raw_jid_forbidden: target_alias must be a department alias, never a raw JID")
        if not token.startswith("@"):
            raise ValueError("target_alias must start with '@'")
        return token.lower()

    @field_validator("source_message_id", "origin_department_id", "requester_actor_id", "purpose", "action")
    @classmethod
    def _validate_no_raw_jid_str(cls, v: str) -> str:
        if contains_raw_jid(v):
            raise ValueError("raw_jid_forbidden in handoff metadata")
        return v

    @field_validator("payload")
    @classmethod
    def _validate_payload(cls, v: dict[str, Any]) -> dict[str, Any]:
        _assert_no_raw_jid_recursive(v, "payload")
        return v


class HandoffAckRecord(BaseModel):
    """Auditable structured acknowledgement persisted in the target workspace."""

    request_id: str
    source_message_id: str
    origin_department_id: str
    target_department_id: str
    reply_to_department_id: str
    requester_actor_id: str
    purpose: str
    action: str
    depth: int
    idempotency_key: str
    status: HandoffStatus
    approval_state: ApprovalState
    created_at: datetime
    expires_at: datetime
    registry_sha256: str
    deduplicated: bool = False
    approved_by: str | None = None
    rejection_reason: str | None = None


def _atomic_write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(payload, indent=2, sort_keys=True, default=str) + "\n"
    fd, tmp_name = tempfile.mkstemp(prefix=".ack-", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(raw)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_name, path)
    except Exception:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise


class HandoffBroker:
    """Fail-closed cross-department handoff broker with restart-safe atomic ack persistence."""

    def __init__(
        self,
        *,
        registry: DepartmentRegistry,
        workspace_base: str | Path,
        default_ttl_seconds: int = 300,
    ) -> None:
        self.registry = registry
        self.workspace_base = Path(workspace_base)
        self.default_ttl_seconds = default_ttl_seconds
        self._records_by_id: dict[str, tuple[HandoffAckRecord, Path]] = {}
        self._id_by_idempotency_key: dict[str, str] = {}
        self._load_existing_acks()

    def _acks_dir_for(self, target_dept: DepartmentConfig) -> Path:
        return self.workspace_base / target_dept.workspace_root / "acks"

    def _load_existing_acks(self) -> None:
        for dept_id in self.registry.active_department_ids:
            dept = self.registry.get_department(dept_id)
            acks_dir = self._acks_dir_for(dept)
            if not acks_dir.is_dir():
                continue
            for ack_file in sorted(acks_dir.glob("*.json")):
                try:
                    data = json.loads(ack_file.read_text(encoding="utf-8"))
                    rec = HandoffAckRecord.model_validate(data)
                except Exception:
                    continue
                self._records_by_id[rec.request_id] = (rec, ack_file)
                self._id_by_idempotency_key[rec.idempotency_key] = rec.request_id

    @staticmethod
    def _needs_owner_approval(origin: DepartmentConfig, target: DepartmentConfig, action: str) -> bool:
        act = action.strip().lower()
        if act in SENSITIVE_ACTIONS:
            return True
        if origin.approval_policy == "owner_confirm_external_write" and "write" in act:
            return True
        if target.approval_policy == "auto_record_owner_approve_prod_change" and "prod" in act:
            return True
        return False

    def submit(
        self,
        request: HandoffRequest,
        *,
        now: datetime | None = None,
    ) -> HandoffAckRecord:
        current = now or datetime.now(timezone.utc)
        expires_at = request.expires_at or (current + timedelta(seconds=self.default_ttl_seconds))
        if expires_at <= current:
            raise HandoffPolicyError("handoff_expired", f"expires_at={expires_at.isoformat()}")

        try:
            origin = self.registry.get_department(request.origin_department_id)
        except RoutingDeniedError as exc:
            raise HandoffPolicyError("unknown_origin_department", str(exc)) from exc
        if origin.status != "active":
            raise HandoffPolicyError("origin_department_not_active", origin.department_id)

        try:
            target = self.registry.resolve_alias(request.target_alias)
        except RoutingDeniedError as exc:
            raise HandoffPolicyError(exc.reason, exc.detail) from exc

        if origin.department_id == target.department_id:
            raise HandoffPolicyError(
                "self_invocation_forbidden",
                f"origin and target both resolved to {origin.department_id}",
            )
        if request.depth > origin.max_handoff_depth:
            raise HandoffPolicyError(
                "max_handoff_depth_exceeded",
                f"depth={request.depth} > max={origin.max_handoff_depth}",
            )
        if target.department_id not in origin.allowed_target_departments:
            raise HandoffPolicyError(
                "target_department_not_allowed",
                f"{origin.department_id} cannot invoke {target.department_id}",
            )

        idem_key = compute_idempotency_key(
            request.source_message_id,
            origin.department_id,
            target.department_id,
            request.action,
        )
        existing_id = self._id_by_idempotency_key.get(idem_key)
        if existing_id is not None and existing_id in self._records_by_id:
            existing_rec, _ = self._records_by_id[existing_id]
            return existing_rec.model_copy(update={"deduplicated": True})

        requires_approval = self._needs_owner_approval(origin, target, request.action)
        status = (
            HandoffStatus.BLOCKED_AWAITING_OWNER_APPROVAL
            if requires_approval
            else HandoffStatus.ACCEPTED
        )
        approval_state = (
            ApprovalState.PENDING_OWNER_APPROVAL
            if requires_approval
            else ApprovalState.NOT_REQUIRED
        )

        record = HandoffAckRecord(
            request_id=f"ho-{uuid.uuid4().hex[:12]}",
            source_message_id=request.source_message_id,
            origin_department_id=origin.department_id,
            target_department_id=target.department_id,
            reply_to_department_id=origin.department_id,
            requester_actor_id=request.requester_actor_id,
            purpose=request.purpose,
            action=request.action,
            depth=request.depth,
            idempotency_key=idem_key,
            status=status,
            approval_state=approval_state,
            created_at=current,
            expires_at=expires_at,
            registry_sha256=self.registry.config_sha256,
            deduplicated=False,
        )
        ack_path = self._acks_dir_for(target) / f"{record.request_id}.json"
        _atomic_write_json(ack_path, record.model_dump(mode="json"))
        self._records_by_id[record.request_id] = (record, ack_path)
        self._id_by_idempotency_key[idem_key] = record.request_id
        return record

    def approve_handoff(self, request_id: str, *, owner_actor_id: str) -> HandoffAckRecord:
        if request_id not in self._records_by_id:
            raise HandoffPolicyError("unknown_request_id", request_id)
        rec, ack_path = self._records_by_id[request_id]
        if rec.status != HandoffStatus.BLOCKED_AWAITING_OWNER_APPROVAL:
            raise HandoffPolicyError("invalid_state_transition", f"status={rec.status}")
        updated = rec.model_copy(
            update={
                "status": HandoffStatus.ACCEPTED,
                "approval_state": ApprovalState.APPROVED,
                "approved_by": owner_actor_id,
            }
        )
        _atomic_write_json(ack_path, updated.model_dump(mode="json"))
        self._records_by_id[request_id] = (updated, ack_path)
        return updated

    def reject_handoff(
        self,
        request_id: str,
        *,
        owner_actor_id: str,
        reason: str = "Rejected by owner",
    ) -> HandoffAckRecord:
        if request_id not in self._records_by_id:
            raise HandoffPolicyError("unknown_request_id", request_id)
        rec, ack_path = self._records_by_id[request_id]
        if rec.status != HandoffStatus.BLOCKED_AWAITING_OWNER_APPROVAL:
            raise HandoffPolicyError("invalid_state_transition", f"status={rec.status}")
        updated = rec.model_copy(
            update={
                "status": HandoffStatus.REJECTED,
                "approval_state": ApprovalState.REJECTED,
                "approved_by": owner_actor_id,
                "rejection_reason": reason,
            }
        )
        _atomic_write_json(ack_path, updated.model_dump(mode="json"))
        self._records_by_id[request_id] = (updated, ack_path)
        return updated
