"""
integrations package marker
Generated: 2026-02-02T03:49:01.248739Z

Role
External integrations, eBay API client wrappers, auth, retry policies.

Inputs and outputs
- No inputs.
- No outputs.

Hard constraints
- No side effects at import time.

Do
- Keep minimal.

Do not
- Do not embed secrets.
- Do not perform auth flows at import time.

Estimated implementation size
- Target: ~10 lines (excluding tests, comments)

Notes
- All timestamps are UTC.
- All DB queries must be parameterized.
- No SELECT * anywhere.
- Prefer created_at_utc, fallback posted_at_utc, never id for time ordering.
- Fail fast on schema drift, zero-row anomalies, or strict verifier failures.
"""
