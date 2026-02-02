from decimal import Decimal

from python.apply.strict_verifier import verify_proposal_strict
from python.core.fee_schedule import FeeSchedule
from python.core.math_cents import ceil_mul_pct_cents


def _fee_schedule() -> FeeSchedule:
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


def _base_cfg() -> dict:
    return {
        "pricing": {"min_buffer_cents": 50, "max_sales_tax_rate_pct": "0.10", "other_fees_buffer_pct": "0"},
        "shipping": {
            "packaging_cents_default": 50,
            "carriers": {"ups_ground": {"base_zone8_rate_cents": 1000, "ship_surcharge_buffer_cents_default": 100}},
            "oversize": {"model_version": "v1", "fail_closed_without_model": True},
        },
        "reserves": {"defaults": {"reserve_pct_cost": "0.10", "reserve_pct_sale": "0.02", "expected_return_event_cents": 0}},
    }


def test_strict_verifier_always_includes_intl_fee_at_0165() -> None:
    proposal = {"proposed_price_cents": 8000, "proposed_qty": 1}
    listing_state = {"currency": "USD", "category_key": "electronics", "ad_pct": 0, "carrier_hint": "ups_ground"}
    snapshot = {
        "dims": {"length_in": 10, "width_in": 8, "height_in": 6},
        "weight_oz": 48,
        "replacement_cost_cents": 2000,
    }
    cfg = _base_cfg()
    decision = verify_proposal_strict(
        proposal=proposal,
        listing_state=listing_state,
        snapshot=snapshot,
        cfg=cfg,
        fee_schedule=_fee_schedule(),
    )
    expected_intl = ceil_mul_pct_cents(decision.components["fee_basis_cents"], Decimal("0.0165"))
    assert decision.components["intl_fee_cents"] == expected_intl


def test_strict_verifier_ignores_config_override_for_intl_pct() -> None:
    proposal = {"proposed_price_cents": 8000, "proposed_qty": 1}
    listing_state = {"currency": "USD", "category_key": "electronics", "ad_pct": 0, "carrier_hint": "ups_ground"}
    snapshot = {
        "dims": {"length_in": 10, "width_in": 8, "height_in": 6},
        "weight_oz": 48,
        "replacement_cost_cents": 2000,
    }
    cfg = _base_cfg()
    cfg["pricing"]["intl_fee_pct_default"] = "0.0"
    decision = verify_proposal_strict(
        proposal=proposal,
        listing_state=listing_state,
        snapshot=snapshot,
        cfg=cfg,
        fee_schedule=_fee_schedule(),
    )
    expected_intl = ceil_mul_pct_cents(decision.components["fee_basis_cents"], Decimal("0.0165"))
    assert decision.components["intl_fee_cents"] == expected_intl
