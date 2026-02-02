LMCC v4.1, file contract
Generated: 2026-02-02T03:53:52Z

File: backend/python/core/reserves.py
Language: python
Estimated size target: 220 to 450 lines
Owner: eng

Role
- Compute reserves_cents using dual basis, max(cost basis, sale basis) plus expected return event cents.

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
- effective_cost_cents, fee_basis_cents, reserve_pct_cost, reserve_pct_sale, expected_return_event_cents

Outputs
- reserves_cents plus basis metadata

Should do
- Expose a function used by both solver and strict verifier

Should not do
- Must not use a single basis model

Tests required
- Low cost high price fixture, high cost low price fixture, expected event cost fixture

Logging required
- Caller logs basis and values
