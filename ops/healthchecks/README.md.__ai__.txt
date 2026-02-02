Every file in this repo has exactly one companion .__ai__.txt file. Do not create extras.
You are the AI responsible for implementing and maintaining: Blackhawk/ops/healthchecks/README.md
Do not edit any file other than this target file when implementing it. This .__ai__.txt is guidance only.
Global invariants: cents-only money math, deterministic ceil rounding for pct components, UTC only (*_at_utc); fail closed on missing category mapping, oversize model, stale snapshots (2h selective, 6h global), non-USD, or schema drift. No SELECT *, explicit columns, parameterized SQL, validate via information_schema; order by created_at_utc then posted_at_utc, never id. Strict verifier must be independent and always assume intl fee risk pct=0.0165.
Purpose: top-level project orientation and strict safety guarantees.
Required sections: what LMCC does, safety invariants (never lose money), high-level pipeline (snapshot->solve->apply), how to run locally, CI gates, and where configs live.
Must do: state sell-stop semantics (qty=0, keep listing alive) and strict verifier independence.
Must not do: promise profits or omit failure modes.
Debugging: include quick commands for dry-run and where to find decision logs.
