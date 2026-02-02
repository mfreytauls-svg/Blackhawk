"""Category mapping validator scaffold."""

from __future__ import annotations

from typing import Any


def run_category_mapping_validator(*, db: Any, run_id: str, logger: Any) -> dict:
    del db, run_id, logger
    raise NotImplementedError(
        "category_mapping_validator.run_category_mapping_validator is intentionally stubbed; "
        "implement fail-closed unmapped SKU sell-stop workflow."
    )
