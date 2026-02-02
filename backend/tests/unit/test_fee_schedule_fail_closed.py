import pytest

from python.core.fee_schedule import FeeSchedule, FeeScheduleError


def _schedule() -> FeeSchedule:
    return FeeSchedule(
        {
            "categories": {
                "books": {
                    "tiers": [
                        {"up_to_fee_basis_cents": 10000, "fvf_pct": "0.12", "cap_cents": None},
                        {"up_to_fee_basis_cents": None, "fvf_pct": "0.08", "cap_cents": 3000},
                    ],
                    "per_order_fee_cents": 0,
                }
            },
            "defaults": {"require_mapping": True},
        }
    )


def test_missing_category_mapping_fails_closed() -> None:
    with pytest.raises(FeeScheduleError, match="missing mapping"):
        _schedule().fvf_for_category("unknown", 5000)


def test_tier_selection_uses_fee_basis_threshold() -> None:
    sched = _schedule()
    low = sched.fvf_for_category("books", 5000)
    high = sched.fvf_for_category("books", 20000)
    assert low["fvf_cents"] == 600  # 12% of 5000
    assert high["fvf_cents"] == 1600  # 8% of 20000


def test_cap_is_applied_when_tier_cap_exists() -> None:
    schedule = FeeSchedule(
        {
            "categories": {
                "capped": {
                    "tiers": [{"up_to_fee_basis_cents": None, "fvf_pct": "0.50", "cap_cents": 900}],
                    "per_order_fee_cents": 0,
                }
            },
            "defaults": {"require_mapping": True},
        }
    )
    result = schedule.fvf_for_category("capped", 5000)
    assert result["fvf_cents"] == 900
    assert result["cap_applied"] is True


def test_missing_fvf_pct_fails_closed() -> None:
    """Tier with missing fvf_pct must fail early with clear error."""
    schedule = FeeSchedule(
        {
            "categories": {
                "broken": {
                    "tiers": [{"up_to_fee_basis_cents": None, "cap_cents": None}],  # Missing fvf_pct
                    "per_order_fee_cents": 0,
                }
            },
            "defaults": {"require_mapping": True},
        }
    )
    with pytest.raises(FeeScheduleError, match="fvf_pct is required"):
        schedule.fvf_for_category("broken", 5000)


def test_float_fvf_pct_fails_closed() -> None:
    """Tier with float fvf_pct must fail with clear error about using quoted strings."""
    schedule = FeeSchedule(
        {
            "categories": {
                "broken": {
                    "tiers": [{"up_to_fee_basis_cents": None, "fvf_pct": 0.12, "cap_cents": None}],
                    "per_order_fee_cents": 0,
                }
            },
            "defaults": {"require_mapping": True},
        }
    )
    with pytest.raises(FeeScheduleError, match="fvf_pct must be a string"):
        schedule.fvf_for_category("broken", 5000)
