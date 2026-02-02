from pathlib import Path

import pytest

from python.jobs import schema_guard


class _FakeDB:
    def __init__(self, schema_rows):
        self._schema_rows = schema_rows

    def fetch_information_schema(self):
        return self._schema_rows


def test_schema_guard_passes_with_required_schema() -> None:
    db = _FakeDB(schema_guard.EXPECTED_SCHEMA_MINIMAL)
    schema_guard.validate_schema(db=db, expected_schema=schema_guard.EXPECTED_SCHEMA_MINIMAL, logger=None)


def test_schema_guard_fails_fast_on_missing_column() -> None:
    broken = dict(schema_guard.EXPECTED_SCHEMA_MINIMAL)
    broken["variant_state"] = set(schema_guard.EXPECTED_SCHEMA_MINIMAL["variant_state"]) - {"current_qty"}
    db = _FakeDB(broken)
    with pytest.raises(schema_guard.SchemaDriftError, match="missing_column:variant_state.current_qty"):
        schema_guard.validate_or_fatal(
            db=db,
            cfg={"schema": {"snapshot_path": str(Path(__file__).resolve().parents[3] / "ci" / "schema_snapshot.sql")}},
            logger=None,
        )
