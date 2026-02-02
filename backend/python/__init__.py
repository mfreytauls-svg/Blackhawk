"""
Backend Python package root
Generated: 2026-02-02T03:49:01.248739Z

Role
Package marker only. Do not place runtime logic here.

Inputs and outputs
- No inputs.
- No outputs.

Hard constraints
- Importing this must not touch network or DB.

Do
- Keep empty or minimal package metadata.

Do not
- Do not import heavy modules here.
- Do not perform side effects at import time.

Estimated implementation size
- Target: ~5 lines (excluding tests, comments)

Notes
- All timestamps are UTC.
- All DB queries must be parameterized.
- No SELECT * anywhere.
- Prefer created_at_utc, fallback posted_at_utc, never id for time ordering.
- Fail fast on schema drift, zero-row anomalies, or strict verifier failures.
"""
