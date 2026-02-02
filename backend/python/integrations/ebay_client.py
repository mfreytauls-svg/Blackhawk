LMCC v4.1, file contract
Generated: 2026-02-02T03:53:52Z

File: backend/python/integrations/ebay_client.py
Language: python
Estimated size target: 250 to 650 lines
Owner: eng

Role
- Thin eBay API client wrapper. Only safe update operations, idempotent and rate limited.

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
- listing id, price_cents, qty

Outputs
- API responses, structured errors

Should do
- Retry 429 with backoff
- Handle 401,403,409,422,500 explicitly
- Log request id and stable codes

Should not do
- Must not change money logic
- Must not swallow API failures

Tests required
- Unit tests for retry logic and error mapping

Logging required
- Integration call logs with redaction, stable codes
