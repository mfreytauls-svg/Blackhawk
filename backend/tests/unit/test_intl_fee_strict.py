"""
test_intl_fee_strict.py, unit tests for strict verifier intl fee behavior

Validates that strict verifier always includes international fee at 0.0165.
"""
from decimal import Decimal

from python.apply.strict_verifier import verify_proposal_strict
from python.core.fee_schedule import FeeSchedule
from python.core.math_cents import ceil_mul_pct_cents


def _fee_schedule() -> FeeSchedule:
    """Create test fee schedule with string pct values."""
    return FeeSchedule(
        {
            "categories": {
                "electronics": {
                    "tiers": [{"up_to_fee_basis_cents": None, "fvf_pct": "0.10", "cap_cents": None}],
                    "per_order_fee_cents": 0,
                }
            },
            "defaults": {"require_mapping": True},
        }
    )


def _cfg() -> dict:
    return {
        "pricing": {
            "min_buffer_cents": 50,
            "max_sales_tax_rate_pct": "0.10",
            "other_fees_buffer_pct": "0",
        },
        "shipping": {
            "packaging_cents_default": 50,
            "carriers": {
                "ups_ground": {
                    "base_zone8_rate_cents": 1000,
                    "ship_surcharge_buffer_cents_default": 100,
                    "oversize_surcharge_buffer_cents": 0,
                    "oversize_rules": {"length_plus_girth_max_in": 200},
                }
            },
            "oversize": {"model_path": "/tmp/oversize-model.bin"},
        },
        "reserves": {
            "defaults": {
                "reserve_pct_cost": "0.10",
                "reserve_pct_sale": "0.02",
                "expected_return_event_cents": 0,
            },
            "by_category": {},
        },
        "paths": {"fees_yaml": "backend/config/fees.yaml"},
    }


def test_strict_verifier_always_includes_intl_fee_at_0165() -> None:
    proposal = {"proposed_price_cents": 8000, "proposed_qty": 1}
    listing_state = {"currency": "USD", "category_key": "electronics", "ad_pct": 0, "carrier_hint": "ups_ground"}
    snapshot = {
        "dims": {"length_in": 10, "width_in": 8, "height_in": 6},
        "weight_oz": 48,
        "replacement_cost_cents": 2000,
    }
    decision = verify_proposal_strict(
        proposal=proposal,
        listing_state=listing_state,
        snapshot=snapshot,
        cfg=_cfg(),
        fee_schedule=_fee_schedule(),
    )
    assert decision["ok"] is True
    assert decision["status"] == "PASS"
    expected_intl = ceil_mul_pct_cents(decision["components"]["fee_basis_cents"], Decimal("0.0165"))
    assert decision["components"]["intl_fee_cents"] == expected_intl


def test_strict_verifier_ignores_config_override_for_intl_pct() -> None:
    proposal = {"proposed_price_cents": 8000, "proposed_qty": 1}
    listing_state = {"currency": "USD", "category_key": "electronics", "ad_pct": 0, "carrier_hint": "ups_ground"}
    snapshot = {
        "dims": {"length_in": 10, "width_in": 8, "height_in": 6},
        "weight_oz": 48,
        "replacement_cost_cents": 2000,
    }
    cfg = _cfg()
    cfg["pricing"]["intl_fee_pct_default"] = "0.0"
    decision = verify_proposal_strict(
        proposal=proposal,
        listing_state=listing_state,
        snapshot=snapshot,
        cfg=cfg,
        fee_schedule=_fee_schedule(),
    )
    assert decision["ok"] is True
    expected_intl = ceil_mul_pct_cents(decision["components"]["fee_basis_cents"], Decimal("0.0165"))
    assert decision["components"]["intl_fee_cents"] == expected_intl


def test_strict_verifier_uses_decimal_not_float_for_intl_pct() -> None:
    from python.core.strict_verifier import STRICT_INTL_FEE_PCT

    assert isinstance(STRICT_INTL_FEE_PCT, Decimal)
    assert STRICT_INTL_FEE_PCT == Decimal("0.0165")
