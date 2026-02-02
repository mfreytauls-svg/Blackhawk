"""Cents-safe deterministic math helpers."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation, ROUND_CEILING


class MoneyMathError(Exception):
    """Custom exception for money math errors."""


def _to_decimal_pct(pct: Decimal | str | int) -> Decimal:
    if isinstance(pct, float):
        raise MoneyMathError(f"pct must not be float (use Decimal or str), got {pct!r}")
    
    if isinstance(pct, Decimal):
        pct_decimal = pct
    elif isinstance(pct, (str, int)):
        # str() avoids binary float accumulation leaking into Decimal context.
        try:
            pct_decimal = Decimal(str(pct))
        except (InvalidOperation, ValueError) as exc:
            raise MoneyMathError(f"pct must be decimal-like, got {pct!r}") from exc
    else:
        raise MoneyMathError(f"pct must be Decimal, str, or int, got {type(pct).__name__}")

    if pct_decimal.is_nan() or pct_decimal.is_infinite():
        raise MoneyMathError("pct must be a finite decimal")
    if pct_decimal < 0:
        raise MoneyMathError(f"pct must be nonnegative, got {pct_decimal}")
    return pct_decimal


def ceil_div(numer: int, denom: int) -> int:
    """Ceiling division for nonnegative integers."""
    if not isinstance(numer, int):
        raise MoneyMathError(f"numer must be int, got {type(numer).__name__}")
    if not isinstance(denom, int):
        raise MoneyMathError(f"denom must be int, got {type(denom).__name__}")
    if numer < 0:
        raise MoneyMathError(f"numer must be nonnegative, got {numer}")
    if denom <= 0:
        raise MoneyMathError(f"denom must be positive, got {denom}")
    
    return 0 if numer == 0 else (numer + denom - 1) // denom


def assert_nonnegative_cents(x: int, field: str) -> None:
    """Raise if cents value is not a nonnegative int."""
    if not isinstance(x, int):
        raise MoneyMathError(f"{field} must be int, got {type(x).__name__}")
    if x < 0:
        raise MoneyMathError(f"{field} must be nonnegative, got {x}")


def clamp_int(x: int, lo: int, hi: int) -> int:
    """Clamp integer x into inclusive [lo, hi]."""
    if not all(isinstance(v, int) for v in (x, lo, hi)):
        raise MoneyMathError("x, lo, and hi must all be ints")
    if lo > hi:
        raise MoneyMathError("lo must be <= hi")
    return min(max(x, lo), hi)


def safe_int(s: object, field: str) -> int:
    """Convert value to int safely, rejecting bool and empty strings."""
    if isinstance(s, bool):
        raise MoneyMathError(f"{field} must be int-like, got bool")
    if isinstance(s, int):
        return s
    if isinstance(s, str):
        raw = s.strip()
        if not raw:
            raise MoneyMathError(f"{field} cannot be empty")
        try:
            return int(raw, 10)
        except ValueError as exc:
            raise MoneyMathError(f"{field} must be an integer string, got {s!r}") from exc
    raise MoneyMathError(f"{field} must be int-like, got {type(s).__name__}")


def ceil_mul_pct_cents(basis_cents: int, pct: Decimal | str | int) -> int:
    """Return ceil(basis_cents * pct) using Decimal math."""
    if not isinstance(basis_cents, int):
        raise MoneyMathError(f"basis_cents must be int, got {type(basis_cents).__name__}")
    if basis_cents < 0:
        raise MoneyMathError(f"basis_cents must be nonnegative, got {basis_cents}")
    pct_decimal = _to_decimal_pct(pct)
    basis_decimal = Decimal(basis_cents)
    result = (basis_decimal * pct_decimal).quantize(Decimal("1"), rounding=ROUND_CEILING)
    return int(result)


def ceil_pct_cents(basis_cents: int, pct: Decimal | str | int) -> int:
    """Backward-compatible alias for ceil_mul_pct_cents."""
    return ceil_mul_pct_cents(basis_cents, pct)
