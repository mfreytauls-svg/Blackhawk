"""Independent pessimistic verifier used by apply gate."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any

from python.apply.status_codes import DecisionStatus, STRICT_PASS
from python.core.fee_model import compute_fee_basis_cents, compute_fees_cents
from python.core.fee_schedule import FeeSchedule, MissingCategoryMappingError, load_fee_schedule
from python.core.math_cents import assert_nonnegative_cents, ceil_mul_pct_cents
from python.core.reserves import reserves_cents as compute_reserves_cents
from python.core.shipping_estimator import estimate_outbound_ship_cents_strict
from python.core.tax_model import tax_basis_cents as compute_tax_basis_cents
from python.core.tax_model import tax_cents_strict

STRICT_INTL_FEE_PCT = Decimal("0.0165")


@dataclass(frozen=True)
class StrictDecision:
    strict_break_even_cents: int
    buffer_cents: int
    decision_status: str
    decision_reason: str
    components: dict[str, int] = field(default_factory=dict)
    calc_at_utc: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


def _cfg(cfg: dict[str, Any], *path: str, default: Any) -> Any:
    value: Any = cfg
    for part in path:
        if not isinstance(value, dict) or part not in value:
            return default
        value = value[part]
    return value


def _load_schedule(cfg: dict[str, Any], fee_schedule: FeeSchedule | None) -> FeeSchedule:
    if fee_schedule is not None:
        return fee_schedule
    path = _cfg(cfg, "paths", "fees_yaml", default="backend/config/fees.yaml")
    return load_fee_schedule(path)


def _status_for_shipping_failure(shipping: dict[str, Any]) -> str:
    return str(shipping.get("status", DecisionStatus.UNPRICEABLE_MISSING_DIMS.value))


def verify_proposal_strict(
    proposal: dict[str, Any],
    listing_state: dict[str, Any],
    snapshot: dict[str, Any],
    cfg: dict[str, Any],
    fee_schedule: FeeSchedule | None = None,
    logger: Any = None,
) -> StrictDecision:
    """Verify proposal against pessimistic break-even and minimum buffer constraints."""
    proposed_price_cents = int(proposal.get("proposed_price_cents", 0))
    assert_nonnegative_cents(proposed_price_cents, "proposed_price_cents")
    min_buffer_cents = int(_cfg(cfg, "pricing", "min_buffer_cents", default=0))
    assert_nonnegative_cents(min_buffer_cents, "min_buffer_cents")

    currency = str(listing_state.get("currency", "USD")).upper()
    if currency != "USD":
        return StrictDecision(
            strict_break_even_cents=10**12,
            buffer_cents=-(10**12),
            decision_status=DecisionStatus.STRICT_REJECT_NEGATIVE_BUFFER.value,
            decision_reason=f"NON_USD_LISTING:{currency}",
            components={},
        )

    shipping_cfg = cfg.get("shipping", {})
    shipping = estimate_outbound_ship_cents_strict(
        dims=snapshot.get("dims"),
        weight_oz=snapshot.get("weight_oz"),
        carrier_hint=listing_state.get("carrier_hint"),
        shipping_cfg=shipping_cfg,
        logger=logger,
    )
    if not shipping.get("ok"):
        status = _status_for_shipping_failure(shipping)
        return StrictDecision(
            strict_break_even_cents=10**12,
            buffer_cents=-(10**12),
            decision_status=status,
            decision_reason=str(shipping.get("reason", "shipping_unpriceable")),
            components={},
        )

    outbound_ship_cents = int(shipping["total_cents"])
    assert_nonnegative_cents(outbound_ship_cents, "outbound_ship_cents")

    effective_cost_cents = snapshot.get("effective_cost_cents", snapshot.get("replacement_cost_cents"))
    if effective_cost_cents is None:
        return StrictDecision(
            strict_break_even_cents=10**12,
            buffer_cents=-(10**12),
            decision_status=DecisionStatus.STRICT_REJECT_NEGATIVE_BUFFER.value,
            decision_reason="MISSING_EFFECTIVE_COST",
            components={},
        )
    effective_cost_cents = int(effective_cost_cents)
    assert_nonnegative_cents(effective_cost_cents, "effective_cost_cents")

    tax_basis = compute_tax_basis_cents(
        item_price_cents=proposed_price_cents,
        outbound_ship_cents=outbound_ship_cents,
    )
    max_tax_rate = _cfg(cfg, "pricing", "max_sales_tax_rate_pct", default="0.115")
    tax_cents = tax_cents_strict(tax_basis_cents=tax_basis, max_sales_tax_rate_pct=max_tax_rate)

    fee_basis = compute_fee_basis_cents(
        item_price_cents=proposed_price_cents,
        outbound_ship_cents=outbound_ship_cents,
        tax_cents=tax_cents,
    )

    category_key = str(listing_state.get("category_key", ""))
    ad_pct = listing_state.get("ad_pct", 0)
    try:
        fees = compute_fees_cents(
            fee_basis_cents=fee_basis,
            category_key=category_key,
            ad_pct=ad_pct,
            assume_intl_fee=True,
            intl_fee_pct=float(STRICT_INTL_FEE_PCT),
            fee_schedule=_load_schedule(cfg, fee_schedule),
            per_order_fee_cents=0,
            logger=logger,
        )
    except MissingCategoryMappingError as exc:
        return StrictDecision(
            strict_break_even_cents=10**12,
            buffer_cents=-(10**12),
            decision_status=DecisionStatus.REQUIRES_CATEGORY_MAP.value,
            decision_reason=str(exc),
            components={},
        )

    reserves_cfg = cfg.get("reserves", {})
    reserves = compute_reserves_cents(
        effective_cost_cents=effective_cost_cents,
        fee_basis_cents=fee_basis,
        category_key=category_key,
        reserves_cfg=reserves_cfg,
    )
    reserves_total = int(reserves["reserves_cents"])
    other_fees_buffer_pct = _cfg(cfg, "pricing", "other_fees_buffer_pct", default="0")
    other_fees_buffer_cents = ceil_mul_pct_cents(fee_basis, other_fees_buffer_pct)

    strict_break_even_cents = (
        effective_cost_cents
        + outbound_ship_cents
        + int(fees["total_fees_cents"])
        + reserves_total
        + other_fees_buffer_cents
    )
    buffer_cents = proposed_price_cents - strict_break_even_cents

    if buffer_cents < 0:
        decision_status = DecisionStatus.STRICT_REJECT_NEGATIVE_BUFFER.value
        decision_reason = "NEGATIVE_BUFFER"
    elif buffer_cents < min_buffer_cents:
        decision_status = DecisionStatus.THIN_BUFFER_SELL_STOP.value
        decision_reason = "THIN_BUFFER"
    else:
        decision_status = STRICT_PASS
        decision_reason = "PASS"

    components = {
        "effective_cost_cents": effective_cost_cents,
        "outbound_ship_cents": outbound_ship_cents,
        "tax_basis_cents": tax_basis,
        "tax_cents": tax_cents,
        "fee_basis_cents": fee_basis,
        "fvf_cents": int(fees["fvf_cents"]),
        "ad_cents": int(fees["ad_cents"]),
        "intl_fee_cents": int(fees["intl_fee_cents"]),
        "per_order_fee_cents": int(fees["per_order_fee_cents"]),
        "total_fees_cents": int(fees["total_fees_cents"]),
        "reserves_cents": reserves_total,
        "other_fees_buffer_cents": other_fees_buffer_cents,
        "min_buffer_cents": min_buffer_cents,
    }
    return StrictDecision(
        strict_break_even_cents=strict_break_even_cents,
        buffer_cents=buffer_cents,
        decision_status=decision_status,
        decision_reason=decision_reason,
        components=components,
    )
