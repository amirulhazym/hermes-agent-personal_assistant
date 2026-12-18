"""Interactive Self-Onboarding state machine for unconfigured WhatsApp groups (Stage H2).

Groups that are unmapped or marked status="onboarding" NEVER load a production
specialist profile. Only an explicit owner actor may walk through the 4-step
guided onboarding questionnaire to produce a validated DepartmentConfig proposal,
which still requires explicit owner confirmation before activation.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

from router.registry import DepartmentConfig, DepartmentRegistry, RoutingDeniedError, contains_raw_jid

OnboardingStep = Literal[
    "step_1_identity",
    "step_2_scope",
    "step_3_targets",
    "step_4_policy",
    "awaiting_confirmation",
    "confirmed",
    "cancelled",
]

STEP_PROMPTS: dict[str, str] = {
    "step_1_identity": "Step 1/4: Provide department_id, display_name, and primary @alias (e.g. 'rnd_ai | Self-Upgrade AI | @rnd').",
    "step_2_scope": "Step 2/4: Describe the specialist's core purpose and strict out-of-scope boundaries.",
    "step_3_targets": "Step 3/4: List allowed target department IDs for cross-department handoffs (comma-separated, or 'none').",
    "step_4_policy": "Step 4/4: Specify approval_policy (e.g. 'owner_confirm_external_write' or 'strict_isolated').",
    "awaiting_confirmation": "Review the proposed DepartmentConfig and reply 'confirm' to lock or 'cancel' to abort.",
}


@dataclass
class OnboardingSession:
    group_jid: str
    owner_actor_id: str
    step: OnboardingStep = "step_1_identity"
    department_id: str = ""
    display_name: str = ""
    alias: str = ""
    purpose: str = ""
    allowed_targets: tuple[str, ...] = ()
    approval_policy: str = "owner_confirm_external_write"
    proposal: DepartmentConfig | None = None
    history: list[str] = field(default_factory=list)


class OnboardingManager:
    """Fail-closed guided onboarding engine for new or unconfigured WhatsApp groups."""

    def __init__(self, registry: DepartmentRegistry, *, owner_actor_ids: set[str]) -> None:
        self._registry = registry
        self._owner_actor_ids = {a.strip() for a in owner_actor_ids if a.strip()}
        self._sessions: dict[str, OnboardingSession] = {}

    def _require_owner(self, actor_id: str) -> None:
        if (actor_id or "").strip() not in self._owner_actor_ids:
            raise RoutingDeniedError("onboarding_owner_only", "Only the owner may onboard a group")

    def start(self, *, group_jid: str, actor_id: str) -> tuple[OnboardingSession, str]:
        self._require_owner(actor_id)
        key = (group_jid or "").strip()
        if not key:
            raise RoutingDeniedError("unknown_group_jid", "empty group_jid")

        # Sandbox groups (e.g. Hermes-Public-Random) and active departments cannot self-onboard
        existing = self._registry._by_jid.get(key)
        if existing is not None:
            if existing.status == "sandbox":
                raise RoutingDeniedError("sandbox_group_denied", f"Sandbox group {existing.department_id} cannot self-onboard")
            if existing.status == "active":
                raise RoutingDeniedError("already_active_department", f"Department {existing.department_id} is already active")
            if existing.status == "disabled":
                raise RoutingDeniedError("disabled_department_denied", f"Department {existing.department_id} is disabled")

        session = OnboardingSession(group_jid=key, owner_actor_id=actor_id.strip())
        self._sessions[key] = session
        return session, STEP_PROMPTS[session.step]

    def advance(self, *, group_jid: str, actor_id: str, answer: str) -> tuple[OnboardingSession, str]:
        self._require_owner(actor_id)
        key = (group_jid or "").strip()
        session = self._sessions.get(key)
        if session is None:
            raise RoutingDeniedError("no_active_onboarding", "Start onboarding before advancing")
        text = (answer or "").strip()
        if text.lower() == "cancel":
            session.step = "cancelled"
            return session, "Onboarding cancelled. Group remains denied/sandboxed."

        session.history.append(text)
        if session.step == "step_1_identity":
            parts = [p.strip() for p in text.split("|")]
            if len(parts) != 3 or not all(parts):
                raise ValueError("Expected 'department_id | display_name | @alias'")
            dept_id, display_name, alias = parts
            if contains_raw_jid(alias) or not alias.startswith("@"):
                raise ValueError("Alias must start with '@' and must never contain a raw JID")
            session.department_id = dept_id.lower()
            session.display_name = display_name
            session.alias = alias.lower()
            session.step = "step_2_scope"
            return session, STEP_PROMPTS[session.step]

        if session.step == "step_2_scope":
            if len(text) < 5:
                raise ValueError("Purpose/scope description is too short")
            session.purpose = text
            session.step = "step_3_targets"
            return session, STEP_PROMPTS[session.step]

        if session.step == "step_3_targets":
            if text.lower() in ("none", ""):
                session.allowed_targets = ()
            else:
                session.allowed_targets = tuple(t.strip() for t in text.split(",") if t.strip())
            session.step = "step_4_policy"
            return session, STEP_PROMPTS[session.step]

        if session.step == "step_4_policy":
            session.approval_policy = text or "owner_confirm_external_write"
            session.proposal = DepartmentConfig(
                department_id=session.department_id,
                display_name=session.display_name,
                whatsapp_group_jid=session.group_jid,
                status="active",
                specialist_profile=f"profiles/{session.department_id}",
                aliases=(session.alias,),
                memory_namespace=f"mem_{session.department_id}",
                workspace_root=f"workspaces/{session.department_id}",
                allowed_target_departments=session.allowed_targets,
                approval_policy=session.approval_policy,
                max_handoff_depth=2 if session.allowed_targets else 0,
            )
            session.step = "awaiting_confirmation"
            return session, STEP_PROMPTS[session.step]

        if session.step == "awaiting_confirmation":
            if text.lower() == "confirm":
                session.step = "confirmed"
                return session, f"Confirmed proposal for {session.department_id} ({session.alias}). Ready to commit to private registry."
            raise ValueError("Reply 'confirm' to finalize or 'cancel' to abort")

        raise RoutingDeniedError("onboarding_already_terminal", f"Session is already {session.step}")
