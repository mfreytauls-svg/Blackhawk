"""
schema_guard.py, schema drift and required columns guardrail
Generated: 2026-02-02T03:49:01.248739Z

Role
Validates DB schema via information_schema, compares required columns, types, and indexes. Blocks apply if drift detected.

Inputs and outputs
- Inputs: DSN, required schema spec.
- Outputs: pass or fail report, machine readable details.

Hard constraints
- Use parameterized queries.
- No SELECT *.

Do
- Query information_schema for required tables and columns.
- Validate columns, types, nullability, and essential indexes.
- Fail fast if anything missing or mismatched.
- Write a schema_guard report row or log event for every run.
- Block deploy on drift, return nonzero exit code in CI and apply jobs.

Do not
- Do not run any apply actions when drift is present.
- Do not assume schema based on ORM models, always validate live schema.

Estimated implementation size
- Target: ~520 lines (excluding tests, comments)

Notes
- All timestamps are UTC.
- All DB queries must be parameterized.
- No SELECT * anywhere.
- Prefer created_at_utc, fallback posted_at_utc, never id for time ordering.
- Fail fast on schema drift, zero-row anomalies, or strict verifier failures.
"""
