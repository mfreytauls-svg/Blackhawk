"""
test_intl_fee_strict.py, intl fee strict inclusion tests
Generated: 2026-02-02T03:49:01.248739Z

Role
Proves strict verifier always includes intl fee cents and blocks proposals that would pass without it.

Inputs and outputs
- Assertions only.

Hard constraints
- No DB, no network.

Do
- Test strict_break_even increases by ceil(fee_basis*0.0165).

Do not
- Do not skip rounding checks.

Estimated implementation size
- Target: ~260 lines (excluding tests, comments)

Notes
- All timestamps are UTC.
- All DB queries must be parameterized.
- No SELECT * anywhere.
- Prefer created_at_utc, fallback posted_at_utc, never id for time ordering.
- Fail fast on schema drift, zero-row anomalies, or strict verifier failures.
"""
