"""Unit & negative security test suite for Tier 2 Multi-Agent Department Router (Slice v1).

Covers:
- T2.1: config/departments.example.yaml (2 active departments + 1 sandbox, ${ENV} placeholders only)
- T2.2: router/registry.py (pre-prompt JID->department resolution, fail-closed deny-by-default)
- T2.3: router/handoff.py (Zero Raw JID rule, self-call block, depth <= 2, sha256 idempotency,
        allowlisted target graph, owner approval gate, expiry, restart-safe atomic ack persistence)
- T2.5: Sanitized ADR hygiene (zero real WhatsApp group JIDs)
"""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from router.handoff import (
    ApprovalState,
    HandoffBroker,
    HandoffPolicyError,
    HandoffRequest,
    HandoffStatus,
    compute_idempotency_key,
)
from router.registry import (
    DepartmentRegistry,
    RoutingDeniedError,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
EXAMPLE_CONFIG = REPO_ROOT / "config" / "departments.example.yaml"
ADR_DOC = REPO_ROOT / "docs" / "architecture" / "multi-agent-department-router-adr.md"

TEST_ENV = {
    "JID_ACCOUNT": "synthetic-group-account-001",
    "JID_HERMES_SYSTEM": "synthetic-group-system-002",
    "JID_SANDBOX": "synthetic-group-sandbox-999",
    "JID_CORE_PM": "dm-core-pm-test",
    "JID_RND_AI": "group-rnd-test",
    "JID_DESIGNER": "group-designer-test",
    "JID_HEALTH_MED": "group-health-test",
    "JID_DEV_ISSUES": "group-dev-test",
    "JID_RESEARCHER": "group-researcher-test",
    "JID_ONBOARDING_EXAMPLE": "group-onboarding-test",
}


@pytest.fixture()
def registry() -> DepartmentRegistry:
    return DepartmentRegistry.from_yaml(EXAMPLE_CONFIG, env=TEST_ENV)


@pytest.fixture()
def broker(registry: DepartmentRegistry, tmp_path: Path) -> HandoffBroker:
    return HandoffBroker(registry=registry, workspace_base=tmp_path)


# ── Positive Routing & Registry Tests ───────────────────────────────────────


def test_loads_example_yaml_and_computes_version_fingerprint(registry: DepartmentRegistry):
    assert registry.schema_version == "2.0"
    assert len(registry.config_sha256) == 64
    assert {"account_finance", "hermes_system", "core_pm", "rnd_ai", "frontend_designer", "health_med", "dev_issues", "researcher"}.issubset(set(registry.active_department_ids))


def test_resolve_mapped_group_jid_to_department_context(registry: DepartmentRegistry):
    decision = registry.resolve_group_jid("synthetic-group-account-001")
    assert decision.allowed is True
    assert decision.department is not None
    assert decision.department.department_id == "account_finance"
    assert decision.department.specialist_profile == "profiles/account-expert"
    assert decision.department.memory_namespace == "mem_account"
    assert decision.department.workspace_root == "workspaces/account"

    sys_decision = registry.resolve_group_jid("synthetic-group-system-002")
    assert sys_decision.allowed is True
    assert sys_decision.department is not None
    assert sys_decision.department.department_id == "hermes_system"
    assert sys_decision.department.memory_namespace == "mem_system"


def test_resolve_alias_case_insensitive(registry: DepartmentRegistry):
    dept = registry.resolve_alias("@SYSTEM-AGENT")
    assert dept.department_id == "hermes_system"
    dept2 = registry.resolve_alias("@ops")
    assert dept2.department_id == "hermes_system"
    dept3 = registry.resolve_alias("@finance-agent")
    assert dept3.department_id == "account_finance"


# ── Positive Handoff Lifecycle, Approval & Restart-Safe Persistence ─────────


def test_valid_handoff_writes_atomic_ack_and_pins_reply_to_origin(
    broker: HandoffBroker, tmp_path: Path
):
    req = HandoffRequest(
        source_message_id="msg-20261209-001",
        origin_department_id="account_finance",
        target_alias="@system-agent",
        requester_actor_id="specialist:account-expert",
        purpose="Record recurring invoice parser timeout issue",
        action="record_issue",
        payload={"component": "invoice-parser", "severity": "medium"},
        depth=1,
    )
    ack = broker.submit(req)
    assert ack.deduplicated is False
    assert ack.status == HandoffStatus.ACCEPTED
    assert ack.approval_state == ApprovalState.NOT_REQUIRED
    assert ack.target_department_id == "hermes_system"
    assert ack.reply_to_department_id == "account_finance"
    expected_key = hashlib.sha256(
        b"msg-20261209-001|account_finance|hermes_system|record_issue"
    ).hexdigest()
    assert ack.idempotency_key == expected_key

    ack_file = tmp_path / "workspaces" / "system" / "acks" / f"{ack.request_id}.json"
    assert ack_file.is_file()
    stored = json.loads(ack_file.read_text(encoding="utf-8"))
    assert stored["idempotency_key"] == expected_key
    assert stored["reply_to_department_id"] == "account_finance"


def test_sensitive_action_blocks_for_owner_approval_then_accepts_or_rejects(
    broker: HandoffBroker,
):
    req_approve = HandoffRequest(
        source_message_id="msg-20261209-002",
        origin_department_id="account_finance",
        target_alias="@system-agent",
        requester_actor_id="specialist:account-expert",
        purpose="Apply production configuration change for billing cron",
        action="prod_change",
        payload={"change": "cron-interval"},
        depth=1,
    )
    ack = broker.submit(req_approve)
    assert ack.status == HandoffStatus.BLOCKED_AWAITING_OWNER_APPROVAL
    assert ack.approval_state == ApprovalState.PENDING_OWNER_APPROVAL

    approved = broker.approve_handoff(ack.request_id, owner_actor_id="owner:amirul")
    assert approved.status == HandoffStatus.ACCEPTED
    assert approved.approval_state == ApprovalState.APPROVED
    assert approved.approved_by == "owner:amirul"

    req_reject = HandoffRequest(
        source_message_id="msg-20261209-003",
        origin_department_id="account_finance",
        target_alias="@system-agent",
        requester_actor_id="specialist:account-expert",
        purpose="Request external write",
        action="external_write",
        payload={"target": "ledger"},
        depth=1,
    )
    ack2 = broker.submit(req_reject)
    assert ack2.status == HandoffStatus.BLOCKED_AWAITING_OWNER_APPROVAL

    rejected = broker.reject_handoff(
        ack2.request_id, owner_actor_id="owner:amirul", reason="Out of scope"
    )
    assert rejected.status == HandoffStatus.REJECTED
    assert rejected.approval_state == ApprovalState.REJECTED
    assert rejected.rejection_reason == "Out of scope"


def test_handoff_idempotency_is_restart_safe_across_fresh_broker(
    registry: DepartmentRegistry, tmp_path: Path
):
    req = HandoffRequest(
        source_message_id="msg-restart-001",
        origin_department_id="account_finance",
        target_alias="@ops",
        requester_actor_id="specialist:account-expert",
        purpose="Report bridge reconnect spike",
        action="record_issue",
        payload={"count": 3},
        depth=1,
    )
    broker1 = HandoffBroker(registry=registry, workspace_base=tmp_path)
    first = broker1.submit(req)
    assert first.deduplicated is False

    # Simulate process restart with a brand-new HandoffBroker reading disk acks
    broker2 = HandoffBroker(registry=registry, workspace_base=tmp_path)
    second = broker2.submit(req)
    assert second.deduplicated is True
    assert second.request_id == first.request_id
    assert second.idempotency_key == first.idempotency_key

    ack_files = list((tmp_path / "workspaces" / "system" / "acks").glob("*.json"))
    assert len(ack_files) == 1


def test_depth_two_handoff_is_allowed(broker: HandoffBroker):
    req = HandoffRequest(
        source_message_id="msg-depth2-001",
        origin_department_id="account_finance",
        target_alias="@system-agent",
        requester_actor_id="specialist:account-expert",
        purpose="Chained diagnostic follow-up at max allowed depth 2",
        action="record_issue",
        payload={"chain": "step-2"},
        depth=2,
    )
    ack = broker.submit(req)
    assert ack.status == HandoffStatus.ACCEPTED
    assert ack.depth == 2


# ── Negative Security Tests (Fail-Closed Invariants) ────────────────────────


def test_unknown_group_jid_fails_closed(registry: DepartmentRegistry):
    with pytest.raises(RoutingDeniedError, match="unknown_group_jid"):
        registry.resolve_group_jid("unmapped-group-xyz")


def test_sandbox_group_fails_closed(registry: DepartmentRegistry):
    with pytest.raises(RoutingDeniedError, match="department_not_active"):
        registry.resolve_group_jid("synthetic-group-sandbox-999")


def test_missing_env_placeholder_fails_closed_at_load():
    with pytest.raises(RoutingDeniedError, match="unresolved_env_placeholder"):
        DepartmentRegistry.from_yaml(EXAMPLE_CONFIG, env={"JID_ACCOUNT": "only-one-set"})


def test_zero_raw_jid_in_target_alias_is_rejected(broker: HandoffBroker):
    with pytest.raises(ValueError, match="raw_jid_forbidden"):
        HandoffRequest(
            source_message_id="msg-sec-001",
            origin_department_id="account_finance",
            target_alias="999999999999999999@g.us",
            requester_actor_id="specialist:account-expert",
            purpose="Attempt direct JID bypass",
            action="record_issue",
            payload={},
            depth=1,
        )


def test_zero_raw_jid_nested_in_payload_is_rejected():
    with pytest.raises(ValueError, match="raw_jid_forbidden"):
        HandoffRequest(
            source_message_id="msg-sec-002",
            origin_department_id="account_finance",
            target_alias="@system-agent",
            requester_actor_id="specialist:account-expert",
            purpose="Smuggle raw JID in nested payload",
            action="record_issue",
            payload={"nested": {"forward_to": "999999999999@g.us"}},
            depth=1,
        )


def test_self_invocation_is_rejected(broker: HandoffBroker):
    req = HandoffRequest(
        source_message_id="msg-sec-003",
        origin_department_id="account_finance",
        target_alias="@account",
        requester_actor_id="specialist:account-expert",
        purpose="Self-call loop attempt",
        action="record_issue",
        payload={},
        depth=1,
    )
    with pytest.raises(HandoffPolicyError, match="self_invocation_forbidden"):
        broker.submit(req)


def test_depth_exceeding_two_is_rejected():
    with pytest.raises(ValueError, match="depth"):
        HandoffRequest(
            source_message_id="msg-sec-004",
            origin_department_id="account_finance",
            target_alias="@system-agent",
            requester_actor_id="specialist:account-expert",
            purpose="Loop depth 3 attempt",
            action="record_issue",
            payload={},
            depth=3,
        )


def test_disallowed_target_department_is_rejected(broker: HandoffBroker):
    # In config/departments.example.yaml, hermes_system does NOT list account_finance as allowed target
    req = HandoffRequest(
        source_message_id="msg-sec-005",
        origin_department_id="hermes_system",
        target_alias="@account",
        requester_actor_id="specialist:system-expert",
        purpose="Unauthorized cross-department call",
        action="record_issue",
        payload={},
        depth=1,
    )
    with pytest.raises(HandoffPolicyError, match="target_department_not_allowed"):
        broker.submit(req)


def test_duplicate_handoff_in_same_session_deduplicates(broker: HandoffBroker, tmp_path: Path):
    req = HandoffRequest(
        source_message_id="msg-dup-001",
        origin_department_id="account_finance",
        target_alias="@system-agent",
        requester_actor_id="specialist:account-expert",
        purpose="Baileys webhook retry test",
        action="record_issue",
        payload={"retry": 1},
        depth=1,
    )
    first = broker.submit(req)
    second = broker.submit(req)
    assert first.deduplicated is False
    assert second.deduplicated is True
    assert second.request_id == first.request_id
    assert len(list((tmp_path / "workspaces" / "system" / "acks").glob("*.json"))) == 1


def test_expired_handoff_is_rejected(broker: HandoffBroker):
    past = datetime.now(timezone.utc) - timedelta(minutes=5)
    req = HandoffRequest(
        source_message_id="msg-exp-001",
        origin_department_id="account_finance",
        target_alias="@system-agent",
        requester_actor_id="specialist:account-expert",
        purpose="Stale queued handoff",
        action="record_issue",
        payload={},
        depth=1,
        expires_at=past,
    )
    with pytest.raises(HandoffPolicyError, match="handoff_expired"):
        broker.submit(req)


def test_public_config_and_adr_contain_zero_real_whatsapp_jids():
    assert EXAMPLE_CONFIG.is_file(), "config/departments.example.yaml must exist"
    assert ADR_DOC.is_file(), "docs/architecture/multi-agent-department-router-adr.md must exist"
    for path in (EXAMPLE_CONFIG, ADR_DOC):
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"1203634\d+", text), f"Live JID leaked in {path.name}"
    cfg_text = EXAMPLE_CONFIG.read_text(encoding="utf-8")
    assert "${JID_ACCOUNT}" in cfg_text
    assert "${JID_HERMES_SYSTEM}" in cfg_text
    assert "@g.us" not in cfg_text
    adr_text = ADR_DOC.read_text(encoding="utf-8")
    assert "Slice v1 Verified" in adr_text
    assert compute_idempotency_key("m", "a", "b", "c") == hashlib.sha256(b"m|a|b|c").hexdigest()
