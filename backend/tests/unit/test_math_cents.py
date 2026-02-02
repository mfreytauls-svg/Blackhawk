"""
test_math_cents.py, unit tests for cents math
Generated: 2026-02-02T03:49:01.248739Z

Role
Validates deterministic rounding, ceil percent logic, and edge case handling.

Inputs and outputs
- Inputs: none.
- Outputs: assertions.

Hard constraints
- No DB, no network.

Do
- Add tests for 0, 1, large cents, pct precision, and invariants.

Do not
- Do not rely on floating point equality.

Estimated implementation size
- Target: ~220 lines (excluding tests, comments)

Notes
- All timestamps are UTC.
- All DB queries must be parameterized.
- No SELECT * anywhere.
- Prefer created_at_utc, fallback posted_at_utc, never id for time ordering.
- Fail fast on schema drift, zero-row anomalies, or strict verifier failures.
"""
