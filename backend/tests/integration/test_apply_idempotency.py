"""
test_apply_idempotency.py, apply idempotency integration tests
Generated: 2026-02-02T03:49:01.248739Z

Role
Ensures rerunning apply_run does not double apply eBay updates and does not duplicate apply_events for same idempotency key.

Inputs and outputs
- Assertions only.

Hard constraints
- No live eBay calls, use stub client.

Do
- Simulate two runs with same inputs, assert single apply_event.

Do not
- Do not rely on timing for uniqueness, use explicit keys.

Estimated implementation size
- Target: ~380 lines (excluding tests, comments)

Notes
- All timestamps are UTC.
- All DB queries must be parameterized.
- No SELECT * anywhere.
- Prefer created_at_utc, fallback posted_at_utc, never id for time ordering.
- Fail fast on schema drift, zero-row anomalies, or strict verifier failures.
"""
