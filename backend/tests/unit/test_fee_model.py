"""Unit tests for fee_model float rejection."""

import pytest
from decimal import Decimal

from python.core.fee_model import compute_fees_cents
from python.core.math_cents import MoneyMathError


class _MockFeeSchedule:
    def fvf_for_category(self, category_key: str, fee_basis_cents: int):
        return {
            "fvf_cents": 100,
            "fvf_pct_used": "0.10",
            "cap_applied": False,
            "per_order_fee_cents": 0,
        }


def test_compute_fees_cents_rejects_float_ad_pct():
    """Test compute_fees_cents rejects float ad_pct."""
    fee_schedule = _MockFeeSchedule()

    with pytest.raises(MoneyMathError, match="got float.*Float pct values are not allowed"):
        compute_fees_cents(
            fee_basis_cents=1000,
            category_key="electronics",
            ad_pct=0.15,  # float - should be rejected
            assume_intl_fee=False,
            intl_fee_pct=Decimal("0.0165"),
            fee_schedule=fee_schedule,
        )


def test_compute_fees_cents_rejects_float_intl_fee_pct():
    """Test compute_fees_cents rejects float intl_fee_pct."""
    fee_schedule = _MockFeeSchedule()

    with pytest.raises(MoneyMathError, match="got float.*Float pct values are not allowed"):
        compute_fees_cents(
            fee_basis_cents=1000,
            category_key="electronics",
            ad_pct=Decimal("0.15"),
            assume_intl_fee=True,
            intl_fee_pct=0.0165,  # float - should be rejected
            fee_schedule=fee_schedule,
        )


def test_compute_fees_cents_accepts_decimal():
    """Test compute_fees_cents accepts Decimal pct values."""
    fee_schedule = _MockFeeSchedule()

    result = compute_fees_cents(
        fee_basis_cents=1000,
        category_key="electronics",
        ad_pct=Decimal("0.15"),
        assume_intl_fee=True,
        intl_fee_pct=Decimal("0.0165"),
        fee_schedule=fee_schedule,
    )

    assert result["fee_basis_cents"] == 1000
    assert result["ad_cents"] > 0
    assert result["intl_fee_cents"] > 0


def test_compute_fees_cents_accepts_string():
    """Test compute_fees_cents accepts string pct values."""
    fee_schedule = _MockFeeSchedule()

    result = compute_fees_cents(
        fee_basis_cents=1000,
        category_key="electronics",
        ad_pct="0.15",
        assume_intl_fee=True,
        intl_fee_pct="0.0165",
        fee_schedule=fee_schedule,
    )

    assert result["fee_basis_cents"] == 1000
    assert result["ad_cents"] > 0
    assert result["intl_fee_cents"] > 0
