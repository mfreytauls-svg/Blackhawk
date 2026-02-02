from python.core.reserves import reserves_cents


BASE_CFG = {
    "defaults": {"reserve_pct_cost": "0.10", "reserve_pct_sale": "0.02", "expected_return_event_cents": 0},
    "by_category": {},
}


def test_sale_basis_dominates_when_fee_basis_is_high() -> None:
    result = reserves_cents(
        effective_cost_cents=1000,
        fee_basis_cents=10000,
        category_key="electronics",
        reserves_cfg=BASE_CFG,
    )
    assert result["cost_basis_reserve_cents"] == 100
    assert result["sale_basis_reserve_cents"] == 200
    assert result["reserves_cents"] == 200
    assert result["dominant_basis"] == "sale"


def test_cost_basis_dominates_when_cost_is_high() -> None:
    result = reserves_cents(
        effective_cost_cents=12000,
        fee_basis_cents=3000,
        category_key="electronics",
        reserves_cfg=BASE_CFG,
    )
    assert result["cost_basis_reserve_cents"] == 1200
    assert result["sale_basis_reserve_cents"] == 60
    assert result["reserves_cents"] == 1200
    assert result["dominant_basis"] == "cost"


def test_expected_return_event_cents_is_added_to_sale_basis() -> None:
    cfg = {
        "defaults": {"reserve_pct_cost": "0.10", "reserve_pct_sale": "0.02", "expected_return_event_cents": 0},
        "by_category": {
            "fragile": {
                "reserve_pct_cost": "0.10",
                "reserve_pct_sale": "0.02",
                "expected_return_event_cents": 150,
            }
        },
    }
    result = reserves_cents(
        effective_cost_cents=2000,
        fee_basis_cents=10000,
        category_key="fragile",
        reserves_cfg=cfg,
    )
    assert result["cost_basis_reserve_cents"] == 200
    assert result["sale_basis_reserve_cents"] == 350  # ceil(10000*0.02) + 150
    assert result["reserves_cents"] == 350
