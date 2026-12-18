"""TDD contract tests for Stage H2 multi-group departments and Interactive Self-Onboarding."""
from __future__ import annotations

from pathlib import Path
import pytest

from router.onboarding import OnboardingManager
from router.registry import DepartmentRegistry, RoutingDeniedError

REPO = Path(__file__).resolve().parents[1]
EXAMPLE_YAML = REPO / "config/departments.example.yaml"

FULL_ENV = {
    "JID_CORE_PM": "dm-core-pm-test",
    "JID_ACCOUNT": "group-account-test",
    "JID_HERMES_SYSTEM": "group-system-test",
    "JID_RND_AI": "group-rnd-test",
    "JID_DESIGNER": "group-designer-test",
    "JID_HEALTH_MED": "group-health-test",
    "JID_DEV_ISSUES": "group-dev-test",
    "JID_RESEARCHER": "group-researcher-test",
    "JID_SANDBOX": "group-sandbox-test",
    "JID_ONBOARDING_EXAMPLE": "group-onboarding-test",
}


def test_stage_h2_registry_loads_all_8_active_departments_and_isolates_health():
    reg = DepartmentRegistry.from_yaml(EXAMPLE_YAML, env=FULL_ENV)
    assert set(reg.active_department_ids) == {
        "core_pm",
        "account_finance",
        "hermes_system",
        "rnd_ai",
        "frontend_designer",
        "health_med",
        "dev_issues",
        "researcher",
    }
    assert reg.resolve_alias("@rnd").department_id == "rnd_ai"
    assert reg.resolve_alias("@dev").department_id == "dev_issues"
    assert reg.resolve_alias("@researcher").department_id == "researcher"
    health = reg.resolve_alias("@health")
    assert health.department_id == "health_med"
    assert health.allowed_target_departments == ()
    assert health.max_handoff_depth == 0


def test_onboarding_status_group_fails_closed_for_normal_routing():
    reg = DepartmentRegistry.from_yaml(EXAMPLE_YAML, env=FULL_ENV)
    assert reg.is_onboarding_group("group-onboarding-test") is True
    assert reg.is_onboarding_group("brand-new-unmapped-group") is True
    with pytest.raises(RoutingDeniedError) as exc:
        reg.resolve_group_jid("group-onboarding-test")
    assert exc.value.reason == "department_not_active"


def test_onboarding_guided_4_step_flow_produces_validated_proposal():
    reg = DepartmentRegistry.from_yaml(EXAMPLE_YAML, env=FULL_ENV)
    mgr = OnboardingManager(reg, owner_actor_ids={"owner-amirul"})

    session, prompt1 = mgr.start(group_jid="brand-new-group", actor_id="owner-amirul")
    assert session.step == "step_1_identity"
    assert "Step 1/4" in prompt1

    session, _ = mgr.advance(group_jid="brand-new-group", actor_id="owner-amirul", answer="finance_ops | Finance Ops | @finance")
    assert session.step == "step_2_scope"

    session, _ = mgr.advance(group_jid="brand-new-group", actor_id="owner-amirul", answer="Track personal invoices and monthly budget.")
    assert session.step == "step_3_targets"

    session, _ = mgr.advance(group_jid="brand-new-group", actor_id="owner-amirul", answer="hermes_system")
    assert session.step == "step_4_policy"

    session, _ = mgr.advance(group_jid="brand-new-group", actor_id="owner-amirul", answer="owner_confirm_external_write")
    assert session.step == "awaiting_confirmation"
    assert session.proposal is not None
    assert session.proposal.department_id == "finance_ops"
    assert session.proposal.aliases == ("@finance",)

    session, done_msg = mgr.advance(group_jid="brand-new-group", actor_id="owner-amirul", answer="confirm")
    assert session.step == "confirmed"
    assert "Confirmed proposal" in done_msg


def test_onboarding_denies_non_owner_and_sandbox_groups():
    reg = DepartmentRegistry.from_yaml(EXAMPLE_YAML, env=FULL_ENV)
    mgr = OnboardingManager(reg, owner_actor_ids={"owner-amirul"})

    with pytest.raises(RoutingDeniedError) as exc1:
        mgr.start(group_jid="brand-new-group", actor_id="random-stranger")
    assert exc1.value.reason == "onboarding_owner_only"

    with pytest.raises(RoutingDeniedError) as exc2:
        mgr.start(group_jid="group-sandbox-test", actor_id="owner-amirul")
    assert exc2.value.reason == "sandbox_group_denied"
