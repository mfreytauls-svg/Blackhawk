"""
test_stale_snapshot_sell_stop.py, snapshot sell stop tests
Generated: 2026-02-02T03:49:01.248739Z

Role
Ensures sell stop triggers at 120 minutes and global stop at 360 minutes and never uses freeze logic.

Inputs and outputs
- Assertions only.

Hard constraints
- No DB, no network.

Do
- Test per SKU thin buffer stop and global stop.

Do not
- Do not accept freezing behavior.

Estimated implementation size
- Target: ~260 lines (excluding tests, comments)

Notes
- All timestamps are UTC.
- All DB queries must be parameterized.
- No SELECT * anywhere.
- Prefer created_at_utc, fallback posted_at_utc, never id for time ordering.
- Fail fast on schema drift, zero-row anomalies, or strict verifier failures.
"""
