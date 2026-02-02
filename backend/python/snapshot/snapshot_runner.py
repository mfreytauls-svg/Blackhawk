"""Snapshot run scaffolding for scrape persistence flow."""

from __future__ import annotations

from datetime import datetime
from typing import Any


def write_snapshot_batch(*, db: Any, batch_meta: dict, logger: Any) -> int:
    del db, batch_meta, logger
    raise NotImplementedError(
        "snapshot_runner.write_snapshot_batch is intentionally stubbed; "
        "implement batch insert and integrity checks before production use."
    )


def write_variant_snapshot(*, db: Any, batch_id: int, snapshot_row: dict, logger: Any) -> None:
    del db, batch_id, snapshot_row, logger
    raise NotImplementedError(
        "snapshot_runner.write_variant_snapshot is intentionally stubbed; "
        "implement per-variant snapshot persistence before production use."
    )


def run_snapshot_runner(
    *,
    now_utc: datetime,
    db: Any,
    config: dict,
    ebay_client: Any,
    logger: Any,
) -> dict:
    del now_utc, db, config, ebay_client, logger
    raise NotImplementedError(
        "snapshot_runner.run_snapshot_runner is intentionally stubbed; "
        "implement scrape orchestration and COMPLETE/FAILED batch transitions."
    )
