LMCC v4.1, file contract
Generated: 2026-02-02T03:53:52Z

File: README.md
Language: markdown
Estimated size target: 200 to 350 lines
Owner: eng, ops

Role
- Repository landing page, how to run, invariants, safety gates, and how to add new SKUs safely.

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
- Developer intent, local dev environment, CI environment

Outputs
- Clear steps to run tests, run jobs, and interpret statuses

Should do
- State the four mandatory gates: intl fee strict, stale sell stop, dual basis reserves, category fee fail closed.
- Explain directory layout and which parts are authoritative.
- Explain how to add category mapping and shipping models safely.

Should not do
- Must not claim domestic only eliminates international fee risk.
- Must not suggest bypassing strict verifier for speed.

Tests required
- Doc lint basic, link checker optional

Logging required
- None

Key statuses
- APPROVED
- STALE_SNAPSHOT_SELL_STOP
- THIN_BUFFER_SELL_STOP
- UNPRICEABLE_OVERSIZE_NO_MODEL
- REQUIRES_CATEGORY_MAP
- SCHEMA_DRIFT_BLOCK
- CALC_MISMATCH_BLOCK
- STRICT_VERIFIER_REJECT_BLOCK
