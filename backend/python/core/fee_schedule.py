"""Fee schedule lookup with tier and cap support."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from typing import Any

from python.core.math_cents import assert_nonnegative_cents, ceil_mul_pct_cents, safe_int

try:
    import yaml
except ModuleNotFoundError:  # pragma: no cover - handled by preflight dependency checks
    yaml = None


class FeeScheduleError(RuntimeError):
    """Raised when fee schedule inputs are invalid or incomplete."""


class MissingCategoryMappingError(FeeScheduleError):
    """Raised when category mapping is required but missing."""


@dataclass(frozen=True)
class FeeTier:
    up_to_fee_basis_cents: int | None
    fvf_pct: Decimal | str | int
    cap_cents: int | None


class FeeSchedule:
    """Lookup helper for category FVF tiers and caps."""

    def __init__(self, source: dict[str, Any]):
        if not isinstance(source, dict):
            raise FeeScheduleError("fee schedule source must be a mapping")
        categories = source.get("categories")
        if not isinstance(categories, dict) or not categories:
            raise FeeScheduleError("fees.yaml must include non-empty categories mapping")
        defaults = source.get("defaults")
        if defaults is None:
            raise FeeScheduleError("fees.yaml must include defaults mapping")
        if not isinstance(defaults, dict):
            raise FeeScheduleError("fees.yaml defaults must be a mapping")
        self._source = source
        self._categories = categories

    @classmethod
    def load_from_path(cls, fees_yaml_path: str) -> "FeeSchedule":
        """Load a FeeSchedule from YAML at the given path."""
        if yaml is None:
            raise FeeScheduleError("PyYAML is required to load fee schedule")
        path = Path(fees_yaml_path)
        try:
            raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        except Exception as exc:
            raise FeeScheduleError(f"failed to parse fees.yaml at {path}: {exc}") from exc
        if not isinstance(raw, dict):
            raise FeeScheduleError("fees.yaml must load to a mapping")
        return cls(raw)

    def fvf_for_category(self, category_key: str, fee_basis_cents: int) -> dict[str, Any]:
        assert_nonnegative_cents(fee_basis_cents, "fee_basis_cents")
        if not category_key:
            raise MissingCategoryMappingError("EWD-FEE-010 missing category_key")

        category = self._categories.get(category_key)
        if category is None:
            raise MissingCategoryMappingError(f"EWD-FEE-010 missing mapping for {category_key}")
        if not isinstance(category, dict):
            raise FeeScheduleError(f"category mapping for {category_key} must be a mapping")

        tiers = self._parse_tiers(category.get("tiers", []))
        tier = self._pick_tier(tiers, fee_basis_cents)
        fvf_cents = ceil_mul_pct_cents(fee_basis_cents, tier.fvf_pct)
        cap_applied = False
        if tier.cap_cents is not None and fvf_cents > tier.cap_cents:
            fvf_cents = tier.cap_cents
            cap_applied = True

        per_order_fee_cents = safe_int(category.get("per_order_fee_cents", 0), "per_order_fee_cents")
        assert_nonnegative_cents(per_order_fee_cents, "per_order_fee_cents")
        return {
            "category_key": category_key,
            "fvf_cents": fvf_cents,
            "fvf_pct_used": str(tier.fvf_pct),
            "cap_applied": cap_applied,
            "cap_cents": tier.cap_cents,
            "per_order_fee_cents": per_order_fee_cents,
        }

    @staticmethod
    def _parse_tiers(raw_tiers: Any) -> list[FeeTier]:
        if not isinstance(raw_tiers, list) or not raw_tiers:
            raise FeeScheduleError("tiers must be a non-empty list")
        tiers: list[FeeTier] = []
        for row in raw_tiers:
            if not isinstance(row, dict):
                raise FeeScheduleError("tier row must be a mapping")
            up_to = row.get("up_to_fee_basis_cents")
            cap = row.get("cap_cents")
            fvf_pct = row.get("fvf_pct")
            if fvf_pct is None:
                raise FeeScheduleError(
                    "fvf_pct is required for each tier but is missing. "
                    "Add fvf_pct as a quoted string like '0.13' to the tier definition."
                )
            if isinstance(fvf_pct, float):
                raise FeeScheduleError(
                    f"fvf_pct must be a string (quoted in YAML), Decimal, or int, got float {fvf_pct!r}. "
                    "Float pct values are not allowed. Use quoted strings like '0.13'."
                )
            if not isinstance(fvf_pct, (Decimal, str, int)):
                raise FeeScheduleError(
                    f"fvf_pct must be a string (quoted in YAML), Decimal, or int, got {type(fvf_pct).__name__}"
                )
            up_to_cents = None if up_to is None else safe_int(up_to, "up_to_fee_basis_cents")
            if up_to_cents is not None:
                assert_nonnegative_cents(up_to_cents, "up_to_fee_basis_cents")
            cap_cents = None if cap is None else safe_int(cap, "cap_cents")
            if cap_cents is not None:
                assert_nonnegative_cents(cap_cents, "cap_cents")
            tiers.append(
                FeeTier(
                    up_to_fee_basis_cents=up_to_cents,
                    fvf_pct=fvf_pct,
                    cap_cents=cap_cents,
                )
            )
        tiers.sort(key=lambda t: (t.up_to_fee_basis_cents is None, t.up_to_fee_basis_cents or 0))
        return tiers

    @staticmethod
    def _pick_tier(tiers: list[FeeTier], fee_basis_cents: int) -> FeeTier:
        for tier in tiers:
            if tier.up_to_fee_basis_cents is None or fee_basis_cents <= tier.up_to_fee_basis_cents:
                return tier
        return tiers[-1]


def load_fee_schedule(fees_yaml_path: str) -> FeeSchedule:
    """Load a FeeSchedule from YAML."""
    return FeeSchedule.load_from_path(fees_yaml_path)
