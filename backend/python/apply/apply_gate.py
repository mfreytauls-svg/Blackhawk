"""Apply gate orchestration enforcing strict verifier and sell-stop rules."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from python.apply.status_codes import DecisionStatus
from python.apply.strict_verifier import verify_proposal_strict
from python.jobs import schema_guard


class ApplyGateFatal(RuntimeError):
    """Raised when invariant violations require aborting the whole apply run."""


def _now_utc() -> datetime:
    return datetime.now(timezone.utc)


def _as_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def _snapshot_age_minutes(latest_snapshot_batch: dict[str, Any], now_utc: datetime) -> int:
    created_at = latest_snapshot_batch.get("created_at_utc")
    if not isinstance(created_at, datetime):
        raise ApplyGateFatal("latest snapshot missing created_at_utc datetime")
    delta = _as_utc(now_utc) - _as_utc(created_at)
    return int(delta.total_seconds() // 60)


def _record_sell_stop(db: Any, variant_id: Any, status: str, reason: str) -> None:
    if hasattr(db, "record_sell_stop"):
        db.record_sell_stop(variant_id=variant_id, status=status, reason=reason)


def _decision_from_strict(variant_id: Any, strict: dict[str, Any]) -> dict[str, Any]:
    return {
        "variant_id": variant_id,
        "ok": bool(strict.get("ok")),
        "status": strict.get("status"),
        "reason": strict.get("reason"),
        "strict_break_even_cents": strict.get("strict_break_even_cents"),
        "strict_buffer_cents": strict.get("strict_buffer_cents"),
        "components": strict.get("components", {}),
    }


def _normalize_strict_result(strict: dict[str, Any]) -> dict[str, Any]:
    """Normalize strict result dict to the current shape."""
    if "status" in strict and "strict_buffer_cents" in strict:
        return strict
    if "decision_status" in strict:
        return {
            "ok": strict.get("decision_status") == "PASS",
            "status": strict.get("decision_status"),
            "reason": strict.get("decision_reason"),
            "strict_break_even_cents": strict.get("strict_break_even_cents"),
            "strict_buffer_cents": strict.get("buffer_cents"),
            "components": strict.get("components", {}),
        }
    return strict


class _LegacyStrictDecision:
    """Attribute-backed wrapper to satisfy legacy record_apply_decision expectations."""

    def __init__(self, strict: dict[str, Any]) -> None:
        self.strict_break_even_cents = strict.get("strict_break_even_cents")
        self.buffer_cents = strict.get("strict_buffer_cents", strict.get("buffer_cents"))
        self.decision_status = strict.get("status", strict.get("decision_status"))
        self.decision_reason = strict.get("reason", strict.get("decision_reason"))
        self.components = strict.get("components", {})
        self.calc_at_utc = strict.get("calc_at_utc")


def _enforce_staleness_and_sell_stop(
    db: Any,
    cfg: dict[str, Any],
    latest_snapshot_batch: dict[str, Any],
    proposals: list[dict[str, Any]],
    now_utc: datetime | None = None,
) -> dict[str, Any]:
    """Apply stale snapshot sell-stop policy (global >6h, selective >2h)."""
    now_utc = now_utc or _now_utc()
    age_minutes = _snapshot_age_minutes(latest_snapshot_batch, now_utc)
    min_buffer_cents = int(cfg.get("pricing", {}).get("min_buffer_cents", 0))
    result = {
        "snapshot_age_minutes": age_minutes,
        "global_sell_stop": False,
        "selective_sell_stop_variant_ids": [],
    }

    if age_minutes > 360:
        result["global_sell_stop"] = True
        for proposal in proposals:
            _record_sell_stop(
                db,
                proposal.get("variant_id"),
                DecisionStatus.STALE_SNAPSHOT_SELL_STOP.value,
                "snapshot_age_minutes_gt_360",
            )
        return result

    if age_minutes > 120:
        stopped: list[Any] = []
        for proposal in proposals:
            state = proposal.get("variant_state", {})
            current_price = int(state.get("current_price_cents", proposal.get("proposed_price_cents", 0)))
            last_strict_break_even = state.get("last_known_strict_break_even_cents")
            if last_strict_break_even is None:
                _record_sell_stop(
                    db,
                    proposal.get("variant_id"),
                    DecisionStatus.STALE_SNAPSHOT_SELL_STOP.value,
                    "missing_last_known_strict_metrics",
                )
                stopped.append(proposal.get("variant_id"))
                continue
            threshold = int(last_strict_break_even) + min_buffer_cents
            if current_price < threshold:
                _record_sell_stop(
                    db,
                    proposal.get("variant_id"),
                    DecisionStatus.STALE_SNAPSHOT_SELL_STOP.value,
                    "snapshot_age_minutes_gt_120_thin_buffer",
                )
                stopped.append(proposal.get("variant_id"))
        result["selective_sell_stop_variant_ids"] = stopped
    return result


def _already_applied(db: Any, run_id: str, variant_id: Any) -> bool:
    if hasattr(db, "has_apply_log"):
        return bool(db.has_apply_log(run_id=run_id, variant_id=variant_id))
    return False


def run_apply_gate(
    run_id: str,
    db: Any,
    cfg: dict[str, Any],
    proposals: list[dict[str, Any]],
    *,
    now_utc: datetime | None = None,
    strict_verify_fn=verify_proposal_strict,
    ebay_client: Any = None,
) -> dict[str, Any]:
    """
    Execute apply-gate ordering:
    1) schema guard
    2) snapshot staleness sell-stop
    3) strict verifier for each proposal
    4) abort on negative-buffer enablement attempt
    5) apply only strict PASS variants
    """
    now_utc = now_utc or _now_utc()
    schema_guard.validate_or_fatal(db=db, cfg=cfg, logger=None)

    if not proposals and not cfg.get("apply", {}).get("safe_idle_allow_zero_counts", False):
        return {
            "aborted": True,
            "abort_reason": DecisionStatus.APPLY_BLOCK_ZERO_COUNTS.value,
            "decisions": [],
            "stats": {"applied": 0, "sell_stopped": 0, "blocked": 0, "errors": 0, "skipped": 0},
        }

    if not hasattr(db, "get_latest_snapshot_batch"):
        raise ApplyGateFatal("db.get_latest_snapshot_batch is required")
    latest_snapshot_batch = db.get_latest_snapshot_batch()
    stale = _enforce_staleness_and_sell_stop(
        db=db,
        cfg=cfg,
        latest_snapshot_batch=latest_snapshot_batch,
        proposals=proposals,
        now_utc=now_utc,
    )
    decisions: list[dict[str, Any]] = []
    stats = {"applied": 0, "sell_stopped": 0, "blocked": 0, "errors": 0, "skipped": 0}

    if stale["global_sell_stop"]:
        for proposal in proposals:
            decisions.append(
                {
                    "variant_id": proposal.get("variant_id"),
                    "ok": False,
                    "status": DecisionStatus.STALE_SNAPSHOT_SELL_STOP.value,
                    "reason": "snapshot_age_minutes_gt_360",
                    "strict_break_even_cents": None,
                    "strict_buffer_cents": None,
                    "components": {},
                }
            )
            stats["sell_stopped"] += 1
        return {"aborted": False, "abort_reason": None, "decisions": decisions, "stats": stats}

    selective_stops = set(stale["selective_sell_stop_variant_ids"])
    min_buffer_cents = int(cfg.get("pricing", {}).get("min_buffer_cents", 0))

    for proposal in proposals:
        variant_id = proposal.get("variant_id")
        if variant_id in selective_stops:
            decisions.append(
                {
                    "variant_id": variant_id,
                    "ok": False,
                    "status": DecisionStatus.STALE_SNAPSHOT_SELL_STOP.value,
                    "reason": "snapshot_age_minutes_gt_120_thin_buffer",
                    "strict_break_even_cents": None,
                    "strict_buffer_cents": None,
                    "components": {},
                }
            )
            stats["sell_stopped"] += 1
            continue

        listing_state = proposal.get("listing_state", {})
        snapshot = proposal.get("snapshot", {})
        strict = _normalize_strict_result(strict_verify_fn(proposal, listing_state, snapshot, cfg))
        decision = _decision_from_strict(variant_id, strict)
        decisions.append(decision)

        proposed_qty = int(proposal.get("proposed_qty", 0))
        strict_buffer = strict.get("strict_buffer_cents")

        if proposed_qty > 0 and strict_buffer is not None:
            if strict_buffer < 0:
                return {
                    "aborted": True,
                    "abort_reason": "negative-buffer enablement attempt",
                    "decisions": decisions,
                    "stats": stats,
                }
            if strict_buffer < min_buffer_cents:
                return {
                    "aborted": True,
                    "abort_reason": "below-min-buffer enablement attempt",
                    "decisions": decisions,
                    "stats": stats,
                }

        status = str(strict.get("status"))
        if status == DecisionStatus.OK_APPLIED.value:
            stats["applied"] += 1
            continue

        if status == "PASS":
            if proposed_qty <= 0:
                _record_sell_stop(db, variant_id, DecisionStatus.THIN_BUFFER_SELL_STOP.value, "non_positive_qty")
                decision["status"] = DecisionStatus.THIN_BUFFER_SELL_STOP.value
                decision["reason"] = "non_positive_qty"
                decision["ok"] = False
                stats["sell_stopped"] += 1
                continue

            if _already_applied(db, run_id, variant_id):
                stats["skipped"] += 1
                decision["status"] = "SKIPPED_IDEMPOTENT"
                decision["reason"] = None
                decision["ok"] = True
                continue

            if ebay_client is not None and hasattr(ebay_client, "update_price_and_qty"):
                ebay_client.update_price_and_qty(
                    ebay_listing_id=str(proposal.get("ebay_listing_id")),
                    price_cents=int(proposal.get("proposed_price_cents", 0)),
                    qty=proposed_qty,
                    idempotency_key=f"{run_id}:{variant_id}",
                    logger=None,
                )
            if hasattr(db, "record_apply_decision"):
                db.record_apply_decision(
                    run_id=run_id,
                    variant_id=variant_id,
                    proposal=proposal,
                    strict_decision=_LegacyStrictDecision(strict),
                    status=DecisionStatus.OK_APPLIED.value,
                )
            decision["status"] = DecisionStatus.OK_APPLIED.value
            decision["reason"] = None
            decision["ok"] = True
            stats["applied"] += 1
            continue

        if status in {
            DecisionStatus.REQUIRES_CATEGORY_MAP.value,
            DecisionStatus.UNPRICEABLE_OVERSIZE_NO_MODEL.value,
            DecisionStatus.UNPRICEABLE_MISSING_DIMS.value,
            DecisionStatus.THIN_BUFFER_SELL_STOP.value,
            DecisionStatus.STALE_SNAPSHOT_SELL_STOP.value,
            DecisionStatus.STRICT_REJECT_NEGATIVE_BUFFER.value,
        }:
            _record_sell_stop(db, variant_id, status, str(strict.get("reason") or "strict_fail"))
            stats["sell_stopped"] += 1
        else:
            stats["blocked"] += 1

    return {"aborted": False, "abort_reason": None, "decisions": decisions, "stats": stats}
