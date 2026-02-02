from python.apply.status_codes import DecisionStatus
from python.core.shipping_estimator import estimate_outbound_ship_cents_strict


def test_oversize_without_model_fails_closed() -> None:
    shipping_cfg = {
        "packaging_cents_default": 50,
        "carriers": {
            "ups_ground": {
                "base_zone8_rate_cents": 1200,
                "ship_surcharge_buffer_cents_default": 500,
                "oversize_surcharge_buffer_cents": 1500,
                "oversize_rules": {"length_plus_girth_max_in": 130},
            }
        },
        "oversize": {"fail_closed_without_model": True},  # model_version intentionally missing
    }
    result = estimate_outbound_ship_cents_strict(
        dims={"length_in": 80, "width_in": 20, "height_in": 20},
        weight_oz=100,
        carrier_hint="ups_ground",
        shipping_cfg=shipping_cfg,
        logger=None,
    )
    assert result["ok"] is False
    assert result["status"] == DecisionStatus.UNPRICEABLE_OVERSIZE_NO_MODEL.value
