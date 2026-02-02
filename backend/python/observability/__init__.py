"""
observability package marker
Generated: 2026-02-02T03:49:01.248739Z

Role
Logging and metrics helpers.

Inputs and outputs
- No inputs.
- No outputs.

Hard constraints
- No side effects at import time beyond safe defaults.

Do
- Keep minimal.

Do not
- Do not configure global logging at import time in a way that breaks tests.

Estimated implementation size
- Target: ~10 lines (excluding tests, comments)

Notes
- All timestamps are UTC.
- All DB queries must be parameterized.
- No SELECT * anywhere.
- Prefer created_at_utc, fallback posted_at_utc, never id for time ordering.
- Fail fast on schema drift, zero-row anomalies, or strict verifier failures.
"""
