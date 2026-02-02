LMCC v4.1, file contract
Generated: 2026-02-02T03:53:52Z

File: backend/python/snapshot/priority_queue.py
Language: python
Estimated size target: 250 to 600 lines
Owner: eng

Role
- Select exactly hourly_budget_variants for refresh using risk scoring. Must log rotation hours.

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
- variant metrics, snapshot age, buffer metrics, velocity metrics

Outputs
- ordered list of variant ids to refresh

Should do
- Enforce exact budget per hour
- Score by thin buffer, velocity, uncertainty, returns

Should not do
- Must not claim full refresh cadence that contradicts budget math

Tests required
- Unit tests for ranking and budget enforcement

Logging required
- EWD-SNAP-020 budget enforced, rotation hours logged
