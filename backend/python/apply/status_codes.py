"""Canonical status and reason codes for apply/sell-stop decisions."""

from __future__ import annotations

from enum import Enum


class DecisionStatus(str, Enum):
    """Stable statuses persisted in decision logs and variant state."""

    OK_APPLIED = "OK_APPLIED"
    REQUIRES_CATEGORY_MAP = "REQUIRES_CATEGORY_MAP"
    UNPRICEABLE_OVERSIZE_NO_MODEL = "UNPRICEABLE_OVERSIZE_NO_MODEL"
    UNPRICEABLE_MISSING_DIMS = "UNPRICEABLE_MISSING_DIMS"
    STALE_SNAPSHOT_SELL_STOP = "STALE_SNAPSHOT_SELL_STOP"
    THIN_BUFFER_SELL_STOP = "THIN_BUFFER_SELL_STOP"
    STRICT_REJECT_NEGATIVE_BUFFER = "STRICT_REJECT_NEGATIVE_BUFFER"
    APPLY_BLOCK_SCHEMA_DRIFT = "APPLY_BLOCK_SCHEMA_DRIFT"
    APPLY_BLOCK_ZERO_COUNTS = "APPLY_BLOCK_ZERO_COUNTS"


# PASS is intentionally separate because it is a verifier result, not a persisted apply state.
STRICT_PASS = "PASS"


STATUS_TO_LOG_CODE = {
    DecisionStatus.OK_APPLIED.value: "EWD-APPLY-001",
    DecisionStatus.REQUIRES_CATEGORY_MAP.value: "EWD-FEE-010",
    DecisionStatus.UNPRICEABLE_OVERSIZE_NO_MODEL.value: "EWD-SHIP-010",
    DecisionStatus.UNPRICEABLE_MISSING_DIMS.value: "EWD-SHIP-010",
    DecisionStatus.STALE_SNAPSHOT_SELL_STOP.value: "EWD-APPLY-030",
    DecisionStatus.THIN_BUFFER_SELL_STOP.value: "EWD-APPLY-021",
    DecisionStatus.STRICT_REJECT_NEGATIVE_BUFFER.value: "EWD-APPLY-020",
    DecisionStatus.APPLY_BLOCK_SCHEMA_DRIFT.value: "EWD-APPLY-040",
    DecisionStatus.APPLY_BLOCK_ZERO_COUNTS.value: "EWD-APPLY-041",
}


def is_sell_stop(status: str) -> bool:
    """True when status implies qty=0 keep-listing behavior."""

    return status in {
        DecisionStatus.REQUIRES_CATEGORY_MAP.value,
        DecisionStatus.UNPRICEABLE_OVERSIZE_NO_MODEL.value,
        DecisionStatus.UNPRICEABLE_MISSING_DIMS.value,
        DecisionStatus.STALE_SNAPSHOT_SELL_STOP.value,
        DecisionStatus.THIN_BUFFER_SELL_STOP.value,
        DecisionStatus.STRICT_REJECT_NEGATIVE_BUFFER.value,
    }


def is_block(status: str) -> bool:
    """True when status blocks the full run."""

    return status in {
        DecisionStatus.APPLY_BLOCK_SCHEMA_DRIFT.value,
        DecisionStatus.APPLY_BLOCK_ZERO_COUNTS.value,
    }
