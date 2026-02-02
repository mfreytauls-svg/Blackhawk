LMCC v4.1, file contract
Generated: 2026-02-02T03:53:52Z

File: backend/runbooks/apply_failures.md
Language: markdown
Estimated size target: 250 to 500 lines
Owner: ops

Role
- Runbook for apply gate failures, status meanings, how to recover safely without enabling loss.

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
- status, logs, batch id

Outputs
- recovery steps

Should do
- Explain each sell stop status and action
- Explain strict verifier reject remediation

Should not do
- Must not manually enable qty without strict verifier pass

Tests required
- N/A

Logging required
- N/A
