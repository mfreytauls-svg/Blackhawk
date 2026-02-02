LMCC v4.1, file contract
Generated: 2026-02-02T03:53:52Z

File: backend/python/apply/apply_gate.py
Language: python
Estimated size target: 350 to 900 lines
Owner: eng

Role
- Apply orchestration. Validates snapshot freshness, schema drift, calc mismatch, strict verifier, then decides updates or sell stops.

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
- calc A proposal, calc B proposal, snapshot batch state, listing state

Outputs
- apply decisions per SKU, DB writes, integration calls to update quantity and price

Should do
- Enforce SELL STOP rules on stale snapshots
- Enforce schema drift block before any pricing change
- Call strict verifier before enabling qty
- Set qty 0 and status on any failure
- Block deploy if any SKU would be enabled with negative buffer

Should not do
- Must not keep selling on stale data
- Must not proceed when schema checks fail

Tests required
- Integration test: stale snapshot triggers qty 0
- Integration test: strict reject blocks enable

Logging required
- EWD-APPLY-001 start
- EWD-APPLY-030 stale sell stop
- EWD-APPLY-040 schema drift block
