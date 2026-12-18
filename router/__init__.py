"""Hermes Multi-Agent Department Router (Tier 2 — Slice v1)."""

from router.handoff import (
    ApprovalState,
    HandoffAckRecord,
    HandoffBroker,
    HandoffPolicyError,
    HandoffRequest,
    HandoffStatus,
    compute_idempotency_key,
)
from router.registry import (
    DepartmentConfig,
    DepartmentRegistry,
    RoutingDecision,
    RoutingDeniedError,
)

__all__ = [
    "ApprovalState",
    "DepartmentConfig",
    "DepartmentRegistry",
    "HandoffAckRecord",
    "HandoffBroker",
    "HandoffPolicyError",
    "HandoffRequest",
    "HandoffStatus",
    "RoutingDecision",
    "RoutingDeniedError",
    "compute_idempotency_key",
]

from router.onboarding import OnboardingManager, OnboardingSession
