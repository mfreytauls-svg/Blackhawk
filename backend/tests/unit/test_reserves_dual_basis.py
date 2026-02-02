"""
test_reserves_dual_basis.py, reserves model tests
Generated: 2026-02-02T03:49:01.248739Z

Role
Ensures sale basis dominates when price high, cost low, and expected_return_event_cents is included correctly.

Inputs and outputs
- Assertions only.

Hard constraints
- No DB, no network.

Do
- Include fixture where cost basis is small but fee basis large.

Do not
- Do not accept approximate values, assert exact cents.

Estimated implementation size
- Target: ~280 lines (excluding tests, comments)

Notes
- All timestamps are UTC.
- All DB queries must be parameterized.
- No SELECT * anywhere.
- Prefer created_at_utc, fallback posted_at_utc, never id for time ordering.
- Fail fast on schema drift, zero-row anomalies, or strict verifier failures.
"""
