"""
test_schema_guard.py, schema drift integration tests
Generated: 2026-02-02T03:49:01.248739Z

Role
Validates schema_guard queries information_schema and fails on missing required columns or type mismatches.

Inputs and outputs
- Assertions only.

Hard constraints
- May use ephemeral DB, must be deterministic.

Do
- Use a test DB schema fixture, assert failure on drift.

Do not
- Do not skip information_schema validation.

Estimated implementation size
- Target: ~340 lines (excluding tests, comments)

Notes
- All timestamps are UTC.
- All DB queries must be parameterized.
- No SELECT * anywhere.
- Prefer created_at_utc, fallback posted_at_utc, never id for time ordering.
- Fail fast on schema drift, zero-row anomalies, or strict verifier failures.
"""
