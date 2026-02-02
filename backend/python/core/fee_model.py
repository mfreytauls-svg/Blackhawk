"""Fee basis and fee component math."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from python.core.math_cents import assert_nonnegative_cents, ceil_mul_pct_cents


def compute_fee_basis_cents(item_price_cents: int, outbound_ship_cents: int, tax_cents: int) -> int:
    """Compute fee basis explicitly as item + outbound shipping + tax."""
    assert_nonnegative_cents(item_price_cents, "item_price_cents")
    assert_nonnegative_cents(outbound_ship_cents, "outbound_ship_cents")
    assert_nonnegative_cents(tax_cents, "tax_cents")
    return item_price_cents + outbound_ship_cents + tax_cents


def compute_fees_cents(
    *,
    fee_basis_cents: int,
    category_key: str,
    ad_pct: Decimal | str | int,
    assume_intl_fee: bool,
    intl_fee_pct: Decimal | str | int,
    fee_schedule: Any,
    per_order_fee_cents: int = 0,
    logger: Any = None,
) -> dict[str, Any]:
    """Compute FVF, promoted ad, intl fee, and total fees in cents."""
    del logger  # caller-owned instrumentation
    assert_nonnegative_cents(fee_basis_cents, "fee_basis_cents")
    assert_nonnegative_cents(per_order_fee_cents, "per_order_fee_cents")
    if not category_key:
        raise ValueError("category_key is required for fee calculation")

    schedule = fee_schedule.fvf_for_category(category_key, fee_basis_cents)
    fvf_cents = int(schedule["fvf_cents"])
    schedule_per_order = int(schedule.get("per_order_fee_cents", 0))
    ad_cents = ceil_mul_pct_cents(fee_basis_cents, ad_pct)
    intl_fee_cents = ceil_mul_pct_cents(fee_basis_cents, intl_fee_pct) if assume_intl_fee else 0
    per_order_total_cents = schedule_per_order + per_order_fee_cents
    total_fees_cents = fvf_cents + ad_cents + intl_fee_cents + per_order_total_cents

    return {
        "fee_basis_cents": fee_basis_cents,
        "category_key": category_key,
        "fvf_cents": fvf_cents,
        "fvf_pct_used": schedule.get("fvf_pct_used"),
        "fvf_cap_applied": bool(schedule.get("cap_applied", False)),
        "ad_pct": str(ad_pct),
        "ad_cents": ad_cents,
        "intl_fee_cents": intl_fee_cents,
        "intl_fee_pct_used": str(intl_fee_pct) if assume_intl_fee else "0",
        "per_order_fee_cents": per_order_total_cents,
        "total_fees_cents": total_fees_cents,
    }
