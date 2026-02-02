LMCC v4.1, file contract
Generated: 2026-02-02T03:53:52Z

File: backend/python/core/fee_model.py
Language: python
Estimated size target: 200 to 450 lines
Owner: eng

Role
- Compute eBay fee cents components from fee_basis_cents. Strict mode must include intl fee cents unconditionally.

Non negotiables that apply everywhere
- Never enable selling if strict verifier says loss or thin buffer.
- Always assume eBay international fee risk when buyer registered country is unknown at pricing time.
- Fail closed on missing category mapping, missing oversize model, or schema drift.
- Prefer UTC timestamps. Store *_at_utc, never local time.
- Do not use SELECT *. Use explicit column lists and explicit mappings.
- Parameterize all SQL. Sanitize all inputs.
- Prefer created_at_utc, then posted_at_utc, never id for dates.
- Fail fast on SQL errors. No silent fallbacks that change money results.
- Log mismatches with stable error codes. Block deploy on zero counts, schema drift, or any enabled SKU with negative buffer.

What this file should do
- Define the behavior, invariants, and boundaries for this component.
- Provide enough detail that another engineer can implement correctly without guessing.
- Define failure modes, statuses, and exactly what gets logged.

What this file must not do
- Must not invent buyer metadata that is unknown at listing time.
- Must not “reduce risk” by removing worst case fees in strict mode.
- Must not reimplement strict verifier logic inside the solver, keep separation.

Inputs
- fee_basis_cents, fvf_pct, ad_pct from listing state, per_order_fee_cents, intl_fee_pct_default

Outputs
- fee components in cents

Should do
- Compute intl_fee_cents as ceil(fee_basis_cents * 0.0165) in strict mode

Should not do
- Must not accept 'domestic only' as a reason to remove intl fee in strict mode

Tests required
- Unit test rounding and strict vs non strict behavior

Logging required
- Return structured breakdown, caller logs it
