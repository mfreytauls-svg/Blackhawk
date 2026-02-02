"""
test_oversize_fail_closed.py, oversize shipping fail closed tests
Generated: 2026-02-02T03:49:01.248739Z

Role
Ensures oversize implied dims without model lead to qty 0 and UNPRICEABLE_OVERSIZE_NO_MODEL.

Inputs and outputs
- Assertions only.

Hard constraints
- No DB, no network.

Do
- Test dims that cross oversize threshold produce fail closed.

Do not
- Do not allow oversize to pass with default buffer.

Estimated implementation size
- Target: ~240 lines (excluding tests, comments)

Notes
- All timestamps are UTC.
- All DB queries must be parameterized.
- No SELECT * anywhere.
- Prefer created_at_utc, fallback posted_at_utc, never id for time ordering.
- Fail fast on schema drift, zero-row anomalies, or strict verifier failures.
"""
