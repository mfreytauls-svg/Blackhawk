# Backend, pricing, strict verification, apply pipeline

This folder implements the money safety logic. If something is ambiguous, default to failing closed, quantity 0, and a specific status code.

Primary entrypoints:
- python/jobs/apply_run.py, orchestrates schema_guard, snapshot validation, solver, strict verifier, apply decisions, optional eBay API calls
- python/apply/apply_gate.py, applies gating rules and sell stop rules
- python/apply/strict_verifier.py, independent strict break even computation
- python/jobs/schema_guard.py, blocks on schema drift

Key invariants:
- strict_break_even_cents includes international fee cents unconditionally when buyer country is unknown.
- strict verifier must not import or call pricing_solver internals, keep separation to avoid identically wrong agreement.
- if snapshot age exceeds thresholds, enforce sell stop, never keep listing sellable on stale basis.

DB discipline rules:
- Validate required columns and types via information_schema at startup and before migrations apply.
- Every query must list columns explicitly.
- Use UTC columns with suffix _utc and enforce UTC in code.

Files in config define defaults and are intentionally conservative.
