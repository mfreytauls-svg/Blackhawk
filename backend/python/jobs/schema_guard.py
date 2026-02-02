"""Schema guard for fail-closed drift detection before risky jobs."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from python.apply.status_codes import DecisionStatus


class SchemaDriftError(RuntimeError):
    """Raised when required table/column schema is missing or incompatible."""


EXPECTED_SCHEMA_MINIMAL = {
    "snapshot_batches": {"id", "created_at_utc", "status", "chosen_count", "catalog_size", "rotation_hours"},
    "variant_snapshots": {"id", "snapshot_batch_id", "variant_id", "created_at_utc"},
    "variant_state": {"variant_id", "sku", "current_price_cents", "current_qty", "updated_at_utc"},
    "apply_decisions": {"id", "run_id", "variant_id", "decision_status", "created_at_utc"},
    "sku_category_map": {"sku", "category_key", "verified_at_utc"},
    "apply_idempotency_logs": {"id", "run_id", "variant_id", "idempotency_key", "created_at_utc"},
}


def load_expected_schema(schema_snapshot_sql_path: str) -> dict[str, set[str]]:
    """
    Return expected schema mapping.

    A full SQL parser is unnecessary for this foundation pass; we rely on the
    explicit canonical minimal schema and keep the snapshot path as a required input.
    """
    path = Path(schema_snapshot_sql_path)
    if not path.exists():
        raise SchemaDriftError(f"schema snapshot not found: {schema_snapshot_sql_path}")
    return EXPECTED_SCHEMA_MINIMAL


def _information_schema_from_db(db: Any) -> dict[str, set[str]]:
    if hasattr(db, "fetch_information_schema"):
        raw = db.fetch_information_schema()
    elif isinstance(db, dict) and "information_schema" in db:
        raw = db["information_schema"]
    else:
        raise SchemaDriftError("db does not expose information_schema data")

    normalized: dict[str, set[str]] = {}
    for table, cols in raw.items():
        if isinstance(cols, dict):
            normalized[table] = set(cols.keys())
        else:
            normalized[table] = {str(col) for col in cols}
    return normalized


def validate_schema(*, db: Any, expected_schema: dict[str, set[str]], logger: Any = None) -> None:
    """Validate required tables and columns from information_schema snapshot."""
    del logger
    actual = _information_schema_from_db(db)
    errors: list[str] = []
    for table, req_cols in expected_schema.items():
        if table not in actual:
            errors.append(f"missing_table:{table}")
            continue
        missing_cols = sorted(req_cols - actual[table])
        for col in missing_cols:
            errors.append(f"missing_column:{table}.{col}")
    if errors:
        raise SchemaDriftError(";".join(errors))


def validate_or_fatal(*, db: Any, cfg: dict[str, Any] | None = None, logger: Any = None) -> None:
    """Convenience wrapper used by jobs/apply gate."""
    cfg = cfg or {}
    snapshot_path = cfg.get("schema", {}).get("snapshot_path", "ci/schema_snapshot.sql")
    try:
        expected = load_expected_schema(snapshot_path)
        validate_schema(db=db, expected_schema=expected, logger=logger)
    except SchemaDriftError as exc:
        raise SchemaDriftError(f"{DecisionStatus.APPLY_BLOCK_SCHEMA_DRIFT.value}:{exc}") from exc
