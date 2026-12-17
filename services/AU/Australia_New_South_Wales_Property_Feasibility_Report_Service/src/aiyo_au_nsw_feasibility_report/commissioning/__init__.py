"""Synthetic commissioning rules for G1 delivery (PRD MVP-08 to MVP-11).

This is an in-memory, offline stand-in for the platform-owned commissioning
behaviour: order state, idempotent payment, per-account isolation, shared
document reuse and invalidation on input change. It lets the acceptance cases
run as tests today. When a platform runtime exists, commissioning moves to the
platform workspace behind the same versioned contract (see the Ports & Adapters standard in CONTRIBUTING.md).
"""
