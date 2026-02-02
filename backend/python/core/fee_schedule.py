"""Fee schedule lookup with tier and cap support."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from python.core.math_cents import assert_nonnegative_cents, ceil_mul_pct_cents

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
    fvf_pct: Any
    cap_cents: int | None


class FeeSchedule:
    """Lookup helper for category FVF tiers and caps."""

    def __init__(self, source: dict[str, Any]):
        self._source = source
        self._categories = source.get("categories", {})
        defaults = source.get("defaults", {})
        self._require_mapping = bool(defaults.get("require_mapping", True))

    def fvf_for_category(self, category_key: str, fee_basis_cents: int) -> dict[str, Any]:
        assert_nonnegative_cents(fee_basis_cents, "fee_basis_cents")
        if not category_key:
            raise MissingCategoryMappingError("EWD-FEE-010 missing category_key")

        category = self._categories.get(category_key)
        if category is None:
            if self._require_mapping:
                raise MissingCategoryMappingError(f"EWD-FEE-010 missing mapping for {category_key}")
            raise FeeScheduleError(f"category mapping missing for {category_key}")

        tiers = self._parse_tiers(category.get("tiers", []))
        tier = self._pick_tier(tiers, fee_basis_cents)
        fvf_cents = ceil_mul_pct_cents(fee_basis_cents, tier.fvf_pct)
        cap_applied = False
        if tier.cap_cents is not None and fvf_cents > tier.cap_cents:
            fvf_cents = tier.cap_cents
            cap_applied = True

        per_order_fee_cents = int(category.get("per_order_fee_cents", 0))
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
            # Reject float fvf_pct values - must be string (quoted in YAML), Decimal, or int
            if isinstance(fvf_pct, float):
                raise FeeScheduleError(
                    f"fvf_pct must be a string (quoted in YAML), Decimal, or int, got float {fvf_pct!r}. "
                    "Float pct values are not allowed. Use quoted strings like '0.13'."
                )
            tiers.append(
                FeeTier(
                    up_to_fee_basis_cents=None if up_to is None else int(up_to),
                    fvf_pct=fvf_pct,
                    cap_cents=None if cap is None else int(cap),
                )
            )
        # keep deterministic ordering: numeric thresholds asc, then None sentinel last.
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
    if yaml is None:
        raise FeeScheduleError("PyYAML is required to load fee schedule")
    path = Path(fees_yaml_path)
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise FeeScheduleError("fees.yaml must load to a mapping")
    return FeeSchedule(data)
