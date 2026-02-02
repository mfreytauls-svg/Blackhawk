"""Unit tests for tax_model float rejection."""

import pytest
from decimal import Decimal

from python.core.tax_model import tax_cents_strict
from python.core.math_cents import MoneyMathError


def test_tax_cents_strict_rejects_float():
    """Test tax_cents_strict rejects float max_sales_tax_rate_pct."""
    with pytest.raises(MoneyMathError, match="pct must not be float"):
        tax_cents_strict(tax_basis_cents=1000, max_sales_tax_rate_pct=0.115)  # float - should be rejected


def test_tax_cents_strict_accepts_decimal():
    """Test tax_cents_strict accepts Decimal pct values."""
    result = tax_cents_strict(tax_basis_cents=1000, max_sales_tax_rate_pct=Decimal("0.115"))
    assert result > 0


def test_tax_cents_strict_accepts_string():
    """Test tax_cents_strict accepts string pct values."""
    result = tax_cents_strict(tax_basis_cents=1000, max_sales_tax_rate_pct="0.115")
    assert result > 0


def test_tax_cents_strict_accepts_int():
    """Test tax_cents_strict accepts int pct values."""
    result = tax_cents_strict(tax_basis_cents=1000, max_sales_tax_rate_pct=0)  # 0% tax
    assert result == 0
