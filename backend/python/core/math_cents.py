"""
math_cents.py, cents safe math primitives
Generated: 2026-02-02T03:49:01.248739Z

Role
Provides deterministic, audited money math helpers, ceil percent cents, rounding rules, and type validation.

Inputs and outputs
- Inputs: integer cents, decimal pct inputs.
- Outputs: integer cents, deterministic results.

Hard constraints
- No DB access.
- No network access.
- Deterministic across platforms and Python versions.

Do
- Implement ceil_pct_cents(basis_cents, pct) with integer cents input and decimal pct input.
- Validate inputs, basis_cents must be int and nonnegative.
- Centralize rounding rules, never duplicate rounding logic across modules.
- Provide unit tests that cover edge cases: 0, 1, large numbers, pct with many decimals.

Do not
- Do not use floating point for final cents results.
- Do not allow negative cents to silently pass through.
- Do not implement business policy here, only math primitives.

Estimated implementation size
- Target: ~180 lines (excluding tests, comments)

Notes
- All timestamps are UTC.
- All DB queries must be parameterized.
- No SELECT * anywhere.
- Prefer created_at_utc, fallback posted_at_utc, never id for time ordering.
- Fail fast on schema drift, zero-row anomalies, or strict verifier failures.
"""
