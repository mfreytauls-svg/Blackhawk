"""
test_fee_schedule_fail_closed.py, fee schedule mapping tests
Generated: 2026-02-02T03:49:01.248739Z

Role
Ensures missing category mapping triggers fail closed behavior, never a silent default.

Inputs and outputs
- Assertions only.

Hard constraints
- No DB, no network.

Do
- Test missing category_key returns fail closed flag.

Do not
- Do not allow fallback rates in production path.

Estimated implementation size
- Target: ~240 lines (excluding tests, comments)

Notes
- All timestamps are UTC.
- All DB queries must be parameterized.
- No SELECT * anywhere.
- Prefer created_at_utc, fallback posted_at_utc, never id for time ordering.
- Fail fast on schema drift, zero-row anomalies, or strict verifier failures.
"""
