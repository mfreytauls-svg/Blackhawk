"""
test_math_cents.py, unit tests for cents math
Generated: 2026-02-02T03:49:01.248739Z

Role
Validates deterministic rounding, ceil percent logic, and edge case handling.

Inputs and outputs
- Inputs: none.
- Outputs: assertions.

Hard constraints
- No DB, no network.

Do
- Add tests for 0, 1, large cents, pct precision, and invariants.

Do not
- Do not rely on floating point equality.

Notes
- All timestamps are UTC.
- All DB queries must be parameterized.
- No SELECT * anywhere.
- Prefer created_at_utc, fallback posted_at_utc, never id for time ordering.
- Fail fast on schema drift, zero-row anomalies, or strict verifier failures.
"""
import pytest
from decimal import Decimal
from python.core.math_cents import ceil_div, ceil_pct_cents, MoneyMathError


def test_ceil_div_basic():
    """Test basic ceiling division cases."""
    assert ceil_div(10, 3) == 4  # 10/3 = 3.33... -> 4
    assert ceil_div(10, 5) == 2  # 10/5 = 2.0 -> 2
    assert ceil_div(0, 5) == 0   # 0/5 = 0 -> 0
    assert ceil_div(1, 1) == 1   # 1/1 = 1 -> 1


def test_ceil_div_edge_cases():
    """Test edge cases for ceiling division."""
    assert ceil_div(1, 2) == 1   # 1/2 = 0.5 -> 1
    assert ceil_div(1, 3) == 1   # 1/3 = 0.33... -> 1
    assert ceil_div(100, 33) == 4  # 100/33 = 3.03... -> 4
    assert ceil_div(999, 1000) == 1  # 999/1000 = 0.999 -> 1


def test_ceil_div_validation():
    """Test input validation for ceil_div."""
    with pytest.raises(MoneyMathError, match="numer must be nonnegative"):
        ceil_div(-1, 5)
    
    with pytest.raises(MoneyMathError, match="denom must be positive"):
        ceil_div(10, 0)
    
    with pytest.raises(MoneyMathError, match="denom must be positive"):
        ceil_div(10, -1)
    
    with pytest.raises(MoneyMathError, match="numer must be int"):
        ceil_div(10.5, 3)
    
    with pytest.raises(MoneyMathError, match="denom must be int"):
        ceil_div(10, 3.0)


def test_ceil_pct_cents_basic():
    """Test basic percentage calculations."""
    assert ceil_pct_cents(100, Decimal("0.15")) == 15  # 100 * 0.15 = 15.0 -> 15
    assert ceil_pct_cents(100, "0.15") == 15  # String input
    assert ceil_pct_cents(100, Decimal("0.10")) == 10  # 100 * 0.10 = 10.0 -> 10
    assert ceil_pct_cents(0, Decimal("0.15")) == 0  # 0 * anything = 0


def test_ceil_pct_cents_rounding():
    """Test ceiling rounding behavior."""
    # 100 * 0.333 = 33.3 -> ceil to 34
    assert ceil_pct_cents(100, Decimal("0.333")) == 34
    
    # 100 * 0.001 = 0.1 -> ceil to 1
    assert ceil_pct_cents(100, Decimal("0.001")) == 1
    
    # 100 * 0.999 = 99.9 -> ceil to 100
    assert ceil_pct_cents(100, Decimal("0.999")) == 100
    
    # 1 * 0.5 = 0.5 -> ceil to 1
    assert ceil_pct_cents(1, Decimal("0.5")) == 1


def test_ceil_pct_cents_large_numbers():
    """Test with large cent values."""
    assert ceil_pct_cents(1000000, Decimal("0.15")) == 150000
    assert ceil_pct_cents(999999, Decimal("0.01")) == 10000  # 9999.99 -> 10000
    assert ceil_pct_cents(1234567, Decimal("0.123456")) == 152415  # 152414.703... -> 152415


def test_ceil_pct_cents_precision():
    """Test precision handling with many decimal places."""
    assert ceil_pct_cents(100, Decimal("0.123456789")) == 13  # 12.345... -> 13
    assert ceil_pct_cents(1000, Decimal("0.0001")) == 1  # 0.1 -> 1
    assert ceil_pct_cents(1, Decimal("0.0000001")) == 1  # Very small -> 1


def test_ceil_pct_cents_validation():
    """Test input validation for ceil_pct_cents."""
    with pytest.raises(MoneyMathError, match="basis_cents must be nonnegative"):
        ceil_pct_cents(-1, Decimal("0.15"))
    
    with pytest.raises(MoneyMathError, match="basis_cents must be int"):
        ceil_pct_cents(100.5, Decimal("0.15"))
    
    with pytest.raises(MoneyMathError, match="pct must be nonnegative"):
        ceil_pct_cents(100, Decimal("-0.15"))
    
    with pytest.raises(MoneyMathError, match="pct must be a finite decimal"):
        ceil_pct_cents(100, Decimal("NaN"))
    
    with pytest.raises(MoneyMathError, match="pct must be a finite decimal"):
        ceil_pct_cents(100, Decimal("Infinity"))
    
    with pytest.raises(MoneyMathError, match="pct must be decimal-like"):
        ceil_pct_cents(100, "not a number")


def test_ceil_pct_cents_float_rejected():
    """Test that float percentage values are rejected fail-closed."""
    with pytest.raises(MoneyMathError, match="pct must not be float"):
        ceil_pct_cents(100, 0.05)
    
    with pytest.raises(MoneyMathError, match="pct must not be float"):
        ceil_pct_cents(100, 0.15)
    
    with pytest.raises(MoneyMathError, match="pct must not be float"):
        ceil_pct_cents(10000, 0.0165)
    
    # Verify Decimal and string still work
    assert ceil_pct_cents(100, Decimal("0.05")) == 5
    assert ceil_pct_cents(100, "0.05") == 5
