"""
tax_model.py, conservative tax modeling for strict verifier
Generated: 2026-02-02T03:49:01.248739Z

Role
Computes tax_cents used for fee basis under conservative max tax percent assumptions.

Inputs and outputs
- Inputs: taxable_basis_cents, tax_rate_pct.
- Outputs: tax_cents.

Hard constraints
- No DB access, caller supplies config.

Do
- Use max_sales_tax_rate_pct from config as conservative ceiling in strict verifier.
- Compute tax_cents = ceil(taxable_basis_cents * tax_rate_pct).
- Document whether fees are applied on tax in your fee model definition.
- Unit test edge cases.

Do not
- Do not attempt to be jurisdictionally perfect for strict mode, strict mode is conservative.
- Do not use id based ordering for tax records, always use created_at_utc.

Estimated implementation size
- Target: ~220 lines (excluding tests, comments)

Notes
- All timestamps are UTC.
- All DB queries must be parameterized.
- No SELECT * anywhere.
- Prefer created_at_utc, fallback posted_at_utc, never id for time ordering.
- Fail fast on schema drift, zero-row anomalies, or strict verifier failures.
"""
