# Migrations

Migrations must be applied in order and must include rollback notes in the migration header comment.

Rules:
- Every migration must be idempotent or guarded, for example, CREATE TABLE IF NOT EXISTS, ADD COLUMN only if missing when supported.
- Every migration must include a companion note in runbooks/schema_drift.md when changing column names or types.
- Every migration must preserve UTC suffixes on time columns.
- Include foreign keys and indexes where needed.

Health checks:
- CI must run schema_guard against information_schema and compare to ci/schema_snapshot.sql derived expectations.
