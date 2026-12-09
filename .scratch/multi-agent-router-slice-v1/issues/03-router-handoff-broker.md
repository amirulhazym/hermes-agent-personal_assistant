# Ticket 03: `router/handoff.py` Pydantic Handoff Broker

**Blocked by:** `02-router-registry-fail-closed.md`

Implement `HandoffRequest`, `HandoffAckRecord`, `HandoffBroker` enforcing Zero Raw JID, no self-call, `depth <= 2`, allowlisted target graph, `sha256` idempotency (restart-safe), `blocked_awaiting_owner_approval` gate, expiry check, and atomic JSON ack writes.
