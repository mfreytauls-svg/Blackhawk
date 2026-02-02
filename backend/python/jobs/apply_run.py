"""
apply_run.py, apply pipeline orchestrator
Generated: 2026-02-02T03:49:01.248739Z

Role
Top level job that runs schema_guard, loads snapshot, runs solver, runs strict verifier, then applies decisions in dry run or live mode.

Inputs and outputs
- Inputs: config, DB state, snapshot batches, apply mode.
- Outputs: apply_decisions, apply_events, optional eBay updates.

Hard constraints
- All timestamps UTC.
- All DB writes in a transaction per batch.
- Idempotent reruns must not double apply.

Do
- Order of operations must be:
- 1 schema_guard, 2 load config, 3 load snapshot and listing state, 4 compute proposals, 5 strict verifier, 6 apply_gate, 7 persist decisions, 8 optionally call ebay_client if mode is live.
- Write decisions for every variant evaluated.
- Exit nonzero if any invariant is violated, including negative enablement, schema drift, or missing category mapping for an enabled SKU.
- Enforce global sell stop thresholds if snapshot stale.

Do not
- Do not call eBay in dry_run mode.
- Do not allow partial updates without decision audit trail.
- Do not continue after strict verifier rejection for any would-be enabled SKU.

Estimated implementation size
- Target: ~720 lines (excluding tests, comments)

Notes
- All timestamps are UTC.
- All DB queries must be parameterized.
- No SELECT * anywhere.
- Prefer created_at_utc, fallback posted_at_utc, never id for time ordering.
- Fail fast on schema drift, zero-row anomalies, or strict verifier failures.
"""
