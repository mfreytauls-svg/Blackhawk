"""
math_cents.py, cents safe math primitives
Generated: 2026-02-02T03:49:01.248739Z

Role
Provides deterministic, audited money math helpers, ceil percent cents, rounding rules, and type validation.

Inputs and outputs
- Inputs: integer cents, decimal pct inputs.
- Outputs: integer cents, deterministic results.

Hard constraints
- No DB access.
- No network access.
- Deterministic across platforms and Python versions.

Do
- Implement ceil_pct_cents(basis_cents, pct) with integer cents input and decimal pct input.
- Validate inputs, basis_cents must be int and nonnegative.
- Centralize rounding rules, never duplicate rounding logic across modules.
- Provide unit tests that cover edge cases: 0, 1, large numbers, pct with many decimals.

Do not
- Do not use floating point for final cents results.
- Do not allow negative cents to silently pass through.
- Do not implement business policy here, only math primitives.

Estimated implementation size
- Target: ~180 lines (excluding tests, comments)

Notes
- All timestamps are UTC.
- All DB queries must be parameterized.
- No SELECT * anywhere.
- Prefer created_at_utc, fallback posted_at_utc, never id for time ordering.
- Fail fast on schema drift, zero-row anomalies, or strict verifier failures.
"""
from decimal import Decimal, ROUND_CEILING, InvalidOperation


class MoneyMathError(Exception):
    """Custom exception for money math errors."""
    pass


def ceil_div(numer: int, denom: int) -> int:
    """
    Ceiling division: returns ceil(numer / denom).
    
    Args:
        numer: Nonnegative integer numerator.
        denom: Positive integer denominator.
    
    Returns:
        Integer result of ceiling division.
    
    Raises:
        MoneyMathError: If numer is negative, denom <= 0, or types are invalid.
    """
    if not isinstance(numer, int):
        raise MoneyMathError(f"numer must be int, got {type(numer).__name__}")
    if not isinstance(denom, int):
        raise MoneyMathError(f"denom must be int, got {type(denom).__name__}")
    if numer < 0:
        raise MoneyMathError(f"numer must be nonnegative, got {numer}")
    if denom <= 0:
        raise MoneyMathError(f"denom must be positive, got {denom}")
    
    if numer == 0:
        return 0
    
    return (numer + denom - 1) // denom


def ceil_pct_cents(basis_cents: int, pct: Decimal | str) -> int:
    """
    Calculate ceiling of basis_cents * pct, returning integer cents.
    
    Uses Decimal arithmetic with ROUND_CEILING to ensure deterministic results.
    
    Args:
        basis_cents: Nonnegative integer cents.
        pct: Decimal or decimal string representing percentage (e.g., "0.15" for 15%).
    
    Returns:
        Integer cents result of ceil(basis_cents * pct).
    
    Raises:
        MoneyMathError: If inputs are invalid (wrong types, negative cents, 
                       invalid pct, NaN/Inf, pct < 0).
    """
    if not isinstance(basis_cents, int):
        raise MoneyMathError(f"basis_cents must be int, got {type(basis_cents).__name__}")
    
    if basis_cents < 0:
        raise MoneyMathError(f"basis_cents must be nonnegative, got {basis_cents}")
    
    # Convert pct to Decimal if it's a string
    if isinstance(pct, str):
        try:
            pct_decimal = Decimal(pct)
        except (InvalidOperation, ValueError) as e:
            raise MoneyMathError(f"pct must be a valid decimal string, got {pct!r}: {e}")
    elif isinstance(pct, Decimal):
        pct_decimal = pct
    else:
        raise MoneyMathError(f"pct must be Decimal or str, got {type(pct).__name__}")
    
    # Check for NaN or Infinity
    if pct_decimal.is_nan():
        raise MoneyMathError("pct cannot be NaN")
    if pct_decimal.is_infinite():
        raise MoneyMathError("pct cannot be Infinity")
    
    # Check for negative percentage
    if pct_decimal < 0:
        raise MoneyMathError(f"pct must be nonnegative, got {pct_decimal}")
    
    # Calculate: basis_cents * pct, then round up
    basis_decimal = Decimal(basis_cents)
    result_decimal = (basis_decimal * pct_decimal).quantize(
        Decimal('1'),
        rounding=ROUND_CEILING
    )
    
    return int(result_decimal)
