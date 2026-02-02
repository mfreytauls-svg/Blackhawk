"""Apply gate orchestration enforcing strict verifier and sell-stop rules."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from python.apply.status_codes import DecisionStatus, STRICT_PASS
from python.apply.strict_verifier import StrictDecision, verify_proposal_strict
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
            last_strict = state.get("last_known_strict_break_even_cents")
            if last_strict is None:
                _record_sell_stop(
                    db,
                    proposal.get("variant_id"),
                    DecisionStatus.THIN_BUFFER_SELL_STOP.value,
                    "missing_last_known_strict_break_even",
                )
                stopped.append(proposal.get("variant_id"))
                continue
            threshold = int(last_strict) + min_buffer_cents
            if current_price < threshold:
                _record_sell_stop(
                    db,
                    proposal.get("variant_id"),
                    DecisionStatus.THIN_BUFFER_SELL_STOP.value,
                    "snapshot_age_minutes_gt_120_thin_buffer",
                )
                stopped.append(proposal.get("variant_id"))
        result["selective_sell_stop_variant_ids"] = stopped
    return result


def _already_applied(db: Any, run_id: str, variant_id: Any) -> bool:
    if hasattr(db, "has_apply_log"):
        return bool(db.has_apply_log(run_id=run_id, variant_id=variant_id))
    return False


def _apply_one_variant(
    db: Any,
    cfg: dict[str, Any],
    proposal: dict[str, Any],
    strict_decision: StrictDecision,
    run_id: str,
    ebay_client: Any = None,
) -> dict[str, Any]:
    """Apply one strict-approved proposal idempotently."""
    del cfg
    variant_id = proposal.get("variant_id")
    if _already_applied(db, run_id, variant_id):
        return {"variant_id": variant_id, "status": "SKIPPED_IDEMPOTENT"}

    if strict_decision.decision_status != STRICT_PASS:
        status = strict_decision.decision_status
        _record_sell_stop(db, variant_id, status, strict_decision.decision_reason)
        if hasattr(db, "record_apply_decision"):
            db.record_apply_decision(
                run_id=run_id,
                variant_id=variant_id,
                proposal=proposal,
                strict_decision=strict_decision,
                status=status,
            )
        return {"variant_id": variant_id, "status": status}

    proposed_price_cents = int(proposal.get("proposed_price_cents", 0))
    proposed_qty = int(proposal.get("proposed_qty", 0))
    if proposed_qty <= 0:
        _record_sell_stop(db, variant_id, DecisionStatus.THIN_BUFFER_SELL_STOP.value, "non_positive_qty")
        return {"variant_id": variant_id, "status": DecisionStatus.THIN_BUFFER_SELL_STOP.value}

    if ebay_client is not None and hasattr(ebay_client, "update_price_and_qty"):
        ebay_client.update_price_and_qty(
            ebay_listing_id=str(proposal.get("ebay_listing_id")),
            price_cents=proposed_price_cents,
            qty=proposed_qty,
            idempotency_key=f"{run_id}:{variant_id}",
            logger=None,
        )

    if hasattr(db, "record_apply_decision"):
        db.record_apply_decision(
            run_id=run_id,
            variant_id=variant_id,
            proposal=proposal,
            strict_decision=strict_decision,
            status=DecisionStatus.OK_APPLIED.value,
        )
    return {"variant_id": variant_id, "status": DecisionStatus.OK_APPLIED.value}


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
        raise ApplyGateFatal(DecisionStatus.APPLY_BLOCK_ZERO_COUNTS.value)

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
    if stale["global_sell_stop"]:
        return {
            "run_id": run_id,
            "global_sell_stop": True,
            "applied": 0,
            "blocked": len(proposals),
            "stale_snapshot_age_minutes": stale["snapshot_age_minutes"],
        }

    summary = {"run_id": run_id, "applied": 0, "sell_stopped": 0, "blocked": 0, "errors": 0}
    for proposal in proposals:
        listing_state = proposal.get("listing_state", {})
        snapshot = proposal.get("snapshot", {})
        strict = strict_verify_fn(proposal, listing_state, snapshot, cfg)

        # Deploy-block rule: never allow qty>0 if strict buffer is negative.
        proposed_qty = int(proposal.get("proposed_qty", 0))
        if proposed_qty > 0 and strict.buffer_cents < 0:
            raise ApplyGateFatal(
                f"negative-buffer enablement attempt variant={proposal.get('variant_id')} "
                f"buffer={strict.buffer_cents}"
            )
        # Companion hard rule: also block enablement below min_buffer.
        min_buffer_cents = int(cfg.get("pricing", {}).get("min_buffer_cents", 0))
        if proposed_qty > 0 and strict.buffer_cents < min_buffer_cents:
            strict = StrictDecision(
                strict_break_even_cents=strict.strict_break_even_cents,
                buffer_cents=strict.buffer_cents,
                decision_status=DecisionStatus.THIN_BUFFER_SELL_STOP.value,
                decision_reason="below_min_buffer",
                components=dict(strict.components),
                calc_at_utc=strict.calc_at_utc,
            )

        result = _apply_one_variant(
            db=db,
            cfg=cfg,
            proposal=proposal,
            strict_decision=strict,
            run_id=run_id,
            ebay_client=ebay_client,
        )
        status = result["status"]
        if status == DecisionStatus.OK_APPLIED.value:
            summary["applied"] += 1
        elif status == "SKIPPED_IDEMPOTENT":
            continue
        elif status in {
            DecisionStatus.REQUIRES_CATEGORY_MAP.value,
            DecisionStatus.UNPRICEABLE_OVERSIZE_NO_MODEL.value,
            DecisionStatus.UNPRICEABLE_MISSING_DIMS.value,
            DecisionStatus.THIN_BUFFER_SELL_STOP.value,
            DecisionStatus.STALE_SNAPSHOT_SELL_STOP.value,
            DecisionStatus.STRICT_REJECT_NEGATIVE_BUFFER.value,
        }:
            summary["sell_stopped"] += 1
        else:
            summary["blocked"] += 1
    return summary
