"""Snapshot prioritization scaffolding."""

from __future__ import annotations

from datetime import datetime
from typing import Any


def score_variant(
    *,
    variant_state: dict,
    sales_velocity: float,
    replacement_uncertainty: float,
    return_exposure: int,
    logger: Any,
) -> float:
    del variant_state, sales_velocity, replacement_uncertainty, return_exposure, logger
    raise NotImplementedError(
        "snapshot.priority_queue.score_variant is intentionally stubbed; "
        "implement deterministic risk scoring before production use."
    )


def select_variants_to_scrape(
    *,
    now_utc: datetime,
    catalog: list,
    budget: int,
    config: dict,
    logger: Any,
) -> list:
    del now_utc, catalog, budget, config, logger
    raise NotImplementedError(
        "snapshot.priority_queue.select_variants_to_scrape is intentionally stubbed; "
        "implement budgeted risk-scored selection before production use."
    )
