"""Dual-basis reserves model used by solver and strict verifier."""

from __future__ import annotations

from typing import Any

from python.core.math_cents import assert_nonnegative_cents, ceil_mul_pct_cents


def _category_overrides(reserves_cfg: dict[str, Any], category_key: str) -> dict[str, Any]:
    by_category = reserves_cfg.get("by_category", {})
    if not isinstance(by_category, dict):
        return {}
    raw = by_category.get(category_key, {})
    return raw if isinstance(raw, dict) else {}


def _cfg_value(
    reserves_cfg: dict[str, Any],
    category_key: str,
    key: str,
    default: Any,
) -> Any:
    defaults = reserves_cfg.get("defaults", {})
    if not isinstance(defaults, dict):
        defaults = {}
    override = _category_overrides(reserves_cfg, category_key)
    return override.get(key, defaults.get(key, default))


def reserves_cents(
    *,
    effective_cost_cents: int,
    fee_basis_cents: int,
    category_key: str,
    reserves_cfg: dict[str, Any],
) -> dict[str, Any]:
    """
    Compute reserve cents using the exact dual-basis formula.

    reserves_cents = max(
        ceil(effective_cost_cents * reserve_pct_cost),
        ceil(fee_basis_cents * reserve_pct_sale) + expected_return_event_cents,
    )
    """
    assert_nonnegative_cents(effective_cost_cents, "effective_cost_cents")
    assert_nonnegative_cents(fee_basis_cents, "fee_basis_cents")
    expected_event = int(_cfg_value(reserves_cfg, category_key, "expected_return_event_cents", 0))
    assert_nonnegative_cents(expected_event, "expected_return_event_cents")

    reserve_pct_cost_raw = _cfg_value(reserves_cfg, category_key, "reserve_pct_cost", "0.10")
    reserve_pct_sale_raw = _cfg_value(reserves_cfg, category_key, "reserve_pct_sale", "0.02")

    # Reject float pct values - must be string (quoted in YAML), Decimal, or int
    if isinstance(reserve_pct_cost_raw, float):
        raise ValueError(
            f"reserve_pct_cost must be a string (quoted in YAML), Decimal, or int, got float {reserve_pct_cost_raw!r}. "
            "Float pct values are not allowed."
        )
    if isinstance(reserve_pct_sale_raw, float):
        raise ValueError(
            f"reserve_pct_sale must be a string (quoted in YAML), Decimal, or int, got float {reserve_pct_sale_raw!r}. "
            "Float pct values are not allowed."
        )

    cost_basis_reserve = ceil_mul_pct_cents(effective_cost_cents, reserve_pct_cost_raw)
    sale_basis_reserve = ceil_mul_pct_cents(fee_basis_cents, reserve_pct_sale_raw) + expected_event
    reserve_total = max(cost_basis_reserve, sale_basis_reserve)
    dominant_basis = "cost" if cost_basis_reserve >= sale_basis_reserve else "sale"

    return {
        "reserves_cents": reserve_total,
        "cost_basis_reserve_cents": cost_basis_reserve,
        "sale_basis_reserve_cents": sale_basis_reserve,
        "reserve_pct_cost": str(reserve_pct_cost_raw),
        "reserve_pct_sale": str(reserve_pct_sale_raw),
        "expected_return_event_cents": expected_event,
        "dominant_basis": dominant_basis,
        "category_key": category_key,
    }
