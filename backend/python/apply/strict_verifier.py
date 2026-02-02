LMCC v4.1, file contract
Generated: 2026-02-02T03:53:52Z

File: backend/python/apply/strict_verifier.py
Language: python
Estimated size target: 250 to 550 lines
Owner: eng

Role
- Independent pessimistic floor check. Does not share solver code, except primitive money helpers. Authoritative for enabling sell.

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
- proposed_price_cents, listing state, cost state, shipping model outputs, fee schedule outputs

Outputs
- strict_break_even_cents, buffer_cents, pass fail decision, reason codes

Should do
- Always include intl fee cents using 0.0165 in strict calculations
- Use ad pct from listing state, not config defaults
- Use dual basis reserves
- Use shipping surcharge buffers
- Fail closed on missing category mapping or oversize no model

Should not do
- Must not call the solver
- Must not accept calc A and calc B agreement as sufficient

Tests required
- Unit tests for strict floor, negative buffer case, thin buffer case

Logging required
- EWD-APPLY-020 strict reject
- EWD-APPLY-021 thin buffer sell stop
