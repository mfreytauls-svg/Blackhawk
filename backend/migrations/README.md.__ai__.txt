Every file in this repo has exactly one companion .__ai__.txt file. Do not create extras.
You are the AI responsible for implementing and maintaining: Blackhawk/backend/migrations/README.md
Do not edit any file other than this target file when implementing it. This .__ai__.txt is guidance only.
Global invariants: cents-only money math, deterministic ceil rounding for pct components, UTC only (*_at_utc); fail closed on missing category mapping, oversize model, stale snapshots (2h selective, 6h global), non-USD, or schema drift. No SELECT *, explicit columns, parameterized SQL, validate via information_schema; order by created_at_utc then posted_at_utc, never id. Strict verifier must be independent and always assume intl fee risk pct=0.0165.
Purpose: migration notes and operational instructions for applying and rolling back schema changes safely.
Required sections: new tables/columns, backfill strategy, rollback strategy, index rationale (with expected query patterns), data fix notes, and schema drift check procedure.
Must do: mention created_at_utc ordering, no id-for-recency rule, and the deploy-block conditions tied to schema_guard.
Must not do: omit rollback steps or hide breaking changes.
Debugging: include a checklist for verifying indexes via EXPLAIN and verifying apply_run can start.
