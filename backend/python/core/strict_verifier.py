"""Independent pessimistic verifier used by apply gate."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from python.core.fee_model import compute_fee_basis_cents, compute_fees_cents
from python.core.fee_schedule import FeeSchedule, FeeScheduleError, MissingCategoryMappingError
from python.core.math_cents import MoneyMathError, assert_nonnegative_cents, ceil_mul_pct_cents
from python.core.reserves import reserves_cents as compute_reserves_cents
from python.core.shipping_estimator import estimate_shipping_cents
from python.core.tax_model import tax_basis_cents as compute_tax_basis_cents
from python.core.tax_model import tax_cents_strict

STRICT_INTL_FEE_PCT = Decimal("0.0165")

STATUS_PASS = "PASS"
STATUS_REQUIRES_CATEGORY_MAP = "REQUIRES_CATEGORY_MAP"
STATUS_UNPRICEABLE_OVERSIZE_NO_MODEL = "UNPRICEABLE_OVERSIZE_NO_MODEL"
STATUS_UNPRICEABLE_MISSING_DIMS = "UNPRICEABLE_MISSING_DIMS"
STATUS_THIN_BUFFER_SELL_STOP = "THIN_BUFFER_SELL_STOP"
STATUS_STRICT_REJECT_NEGATIVE_BUFFER = "STRICT_REJECT_NEGATIVE_BUFFER"

# Backward-compatible type alias for legacy imports.
StrictDecision = dict[str, Any]


def _fail(status: str, reason: str | None) -> dict[str, Any]:
    return {
        "ok": False,
        "status": status,
        "reason": reason,
        "strict_break_even_cents": None,
        "strict_buffer_cents": None,
        "components": {},
    }


def _require_mapping(cfg: dict[str, Any], key: str) -> dict[str, Any]:
    value = cfg.get(key)
    if not isinstance(value, dict):
        raise ValueError(f"{key} must be a mapping")
    return value


def _require_key(cfg: dict[str, Any], key: str) -> Any:
    if key not in cfg:
        raise ValueError(f"missing required config key {key}")
    return cfg[key]


def verify_proposal_strict(
    proposal: dict[str, Any],
    listing_state: dict[str, Any],
    snapshot: dict[str, Any],
    cfg: dict[str, Any],
    fee_schedule: FeeSchedule | None = None,
    logger: Any = None,
) -> dict[str, Any]:
    """Verify proposal against pessimistic break-even and minimum buffer constraints."""
    del logger
    try:
        pricing_cfg = _require_mapping(cfg, "pricing")
        min_buffer_cents = int(_require_key(pricing_cfg, "min_buffer_cents"))
        assert_nonnegative_cents(min_buffer_cents, "min_buffer_cents")
    except Exception as exc:
        return _fail(STATUS_STRICT_REJECT_NEGATIVE_BUFFER, f"MISSING_CONFIG:{exc}")

    proposed_price_cents = int(proposal.get("proposed_price_cents", 0))
    assert_nonnegative_cents(proposed_price_cents, "proposed_price_cents")

    currency = str(listing_state.get("currency", "USD")).upper()
    if currency != "USD":
        return _fail(STATUS_STRICT_REJECT_NEGATIVE_BUFFER, f"NON_USD_LISTING:{currency}")

    try:
        shipping_cfg = _require_mapping(cfg, "shipping")
    except Exception as exc:
        return _fail(STATUS_UNPRICEABLE_MISSING_DIMS, f"MISSING_SHIPPING_CONFIG:{exc}")

    shipping = estimate_shipping_cents(
        dims=snapshot.get("dims"),
        weight_oz=snapshot.get("weight_oz"),
        carrier_hint=listing_state.get("carrier_hint"),
        shipping_cfg=shipping_cfg,
    )
    if not shipping.get("ok"):
        status = str(shipping.get("status", STATUS_UNPRICEABLE_MISSING_DIMS))
        reason = str(shipping.get("reason", "shipping_unpriceable"))
        return _fail(status, reason)

    outbound_ship_cents = int(shipping["shipping_cents"])
    assert_nonnegative_cents(outbound_ship_cents, "outbound_ship_cents")

    effective_cost_cents = snapshot.get("effective_cost_cents", snapshot.get("replacement_cost_cents"))
    if effective_cost_cents is None:
        return _fail(STATUS_STRICT_REJECT_NEGATIVE_BUFFER, "MISSING_EFFECTIVE_COST")
    effective_cost_cents = int(effective_cost_cents)
    assert_nonnegative_cents(effective_cost_cents, "effective_cost_cents")

    tax_basis = compute_tax_basis_cents(
        item_price_cents=proposed_price_cents,
        outbound_ship_cents=outbound_ship_cents,
    )
    try:
        max_tax_rate = _require_key(pricing_cfg, "max_sales_tax_rate_pct")
        tax_cents = tax_cents_strict(tax_basis_cents=tax_basis, max_sales_tax_rate_pct=max_tax_rate)
    except (MoneyMathError, ValueError, TypeError) as exc:
        return _fail(STATUS_STRICT_REJECT_NEGATIVE_BUFFER, f"INVALID_TAX_RATE:{exc}")

    fee_basis = compute_fee_basis_cents(
        item_price_cents=proposed_price_cents,
        outbound_ship_cents=outbound_ship_cents,
        tax_cents=tax_cents,
    )

    category_key = str(listing_state.get("category_key", ""))
    ad_pct = listing_state.get("ad_pct", 0)
    if isinstance(ad_pct, float):
        return _fail(STATUS_STRICT_REJECT_NEGATIVE_BUFFER, "AD_PCT_FLOAT_NOT_ALLOWED")

    try:
        if fee_schedule is None:
            paths_cfg = _require_mapping(cfg, "paths")
            fees_yaml = _require_key(paths_cfg, "fees_yaml")
            fee_schedule = FeeSchedule.load_from_path(str(fees_yaml))
        fees = compute_fees_cents(
            fee_basis_cents=fee_basis,
            category_key=category_key,
            ad_pct=ad_pct,
            assume_intl_fee=True,
            intl_fee_pct=STRICT_INTL_FEE_PCT,
            fee_schedule=fee_schedule,
            per_order_fee_cents=0,
            logger=None,
        )
    except MissingCategoryMappingError as exc:
        return _fail(STATUS_REQUIRES_CATEGORY_MAP, str(exc))
    except (FeeScheduleError, MoneyMathError, ValueError, TypeError) as exc:
        return _fail(STATUS_STRICT_REJECT_NEGATIVE_BUFFER, f"FEE_SCHEDULE_ERROR:{exc}")

    try:
        reserves_cfg = _require_mapping(cfg, "reserves")
        reserves = compute_reserves_cents(
            effective_cost_cents=effective_cost_cents,
            fee_basis_cents=fee_basis,
            category_key=category_key,
            reserves_cfg=reserves_cfg,
        )
    except Exception as exc:
        return _fail(STATUS_STRICT_REJECT_NEGATIVE_BUFFER, f"RESERVES_ERROR:{exc}")

    reserves_total = int(reserves["reserves_cents"])
    other_fees_buffer_pct = pricing_cfg.get("other_fees_buffer_pct", "0")
    try:
        other_fees_buffer_cents = ceil_mul_pct_cents(fee_basis, other_fees_buffer_pct)
    except (MoneyMathError, ValueError, TypeError) as exc:
        return _fail(STATUS_STRICT_REJECT_NEGATIVE_BUFFER, f"OTHER_FEES_BUFFER_ERROR:{exc}")

    strict_break_even_cents = (
        effective_cost_cents
        + outbound_ship_cents
        + int(fees["total_fees_cents"])
        + reserves_total
        + other_fees_buffer_cents
    )
    strict_buffer_cents = proposed_price_cents - strict_break_even_cents

    if strict_buffer_cents < 0:
        status = STATUS_STRICT_REJECT_NEGATIVE_BUFFER
        reason = "NEGATIVE_BUFFER"
        ok = False
    elif strict_buffer_cents < min_buffer_cents:
        status = STATUS_THIN_BUFFER_SELL_STOP
        reason = "THIN_BUFFER"
        ok = False
    else:
        status = STATUS_PASS
        reason = None
        ok = True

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
        "reserves": reserves,
        "other_fees_buffer_cents": other_fees_buffer_cents,
        "min_buffer_cents": min_buffer_cents,
        "shipping_cents": outbound_ship_cents,
    }
    return {
        "ok": ok,
        "status": status,
        "reason": reason,
        "strict_break_even_cents": strict_break_even_cents,
        "strict_buffer_cents": strict_buffer_cents,
        "components": components,
    }
