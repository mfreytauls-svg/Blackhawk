"""Conservative tax helpers for strict verification."""

from __future__ import annotations

from decimal import Decimal

from python.core.math_cents import assert_nonnegative_cents, ceil_mul_pct_cents


def tax_basis_cents(*, item_price_cents: int, outbound_ship_cents: int) -> int:
    """Define tax basis explicitly: item price plus outbound shipping."""
    assert_nonnegative_cents(item_price_cents, "item_price_cents")
    assert_nonnegative_cents(outbound_ship_cents, "outbound_ship_cents")
    return item_price_cents + outbound_ship_cents


def tax_cents_strict(*, tax_basis_cents: int, max_sales_tax_rate_pct: Decimal | str | int) -> int:
    """Pessimistic tax estimate using configured max rate and ceil rounding."""
    assert_nonnegative_cents(tax_basis_cents, "tax_basis_cents")
    return ceil_mul_pct_cents(tax_basis_cents, max_sales_tax_rate_pct)
