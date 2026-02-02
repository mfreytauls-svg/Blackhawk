"""Strict/solver shipping estimators with fail-closed outcomes."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from python.core.math_cents import assert_nonnegative_cents

STATUS_OK = "OK"
STATUS_UNPRICEABLE_OVERSIZE_NO_MODEL = "UNPRICEABLE_OVERSIZE_NO_MODEL"
STATUS_UNPRICEABLE_MISSING_DIMS = "UNPRICEABLE_MISSING_DIMS"


def _is_missing_dims(dims: dict[str, Any] | None, weight_oz: int | None) -> bool:
    if not isinstance(dims, dict) or weight_oz is None:
        return True
    required = ("length_in", "width_in", "height_in")
    return any(key not in dims for key in required)


def _resolve_carrier(carrier_hint: str | None, shipping_cfg: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    carriers = shipping_cfg.get("carriers", {})
    if not isinstance(carriers, dict) or not carriers:
        return "default", {}
    if carrier_hint and carrier_hint in carriers:
        return carrier_hint, carriers[carrier_hint]
    first = next(iter(carriers.items()))
    return first[0], first[1]


def _oversize_implied(dims: dict[str, Any], carrier_cfg: dict[str, Any]) -> bool:
    rules = carrier_cfg.get("oversize_rules", {})
    if not isinstance(rules, dict):
        return False
    max_lpg = rules.get("length_plus_girth_max_in")
    if max_lpg is None:
        return False
    length = int(dims["length_in"])
    width = int(dims["width_in"])
    height = int(dims["height_in"])
    lpg = length + (2 * width) + (2 * height)
    return lpg > int(max_lpg)


def _fail(status: str, reason: str) -> dict[str, Any]:
    return {"ok": False, "shipping_cents": None, "status": status, "reason": reason}


def estimate_shipping_cents(
    *,
    dims: dict[str, Any] | None,
    weight_oz: int | None,
    carrier_hint: str | None,
    shipping_cfg: dict[str, Any],
) -> dict[str, Any]:
    """Estimate outbound shipping with fail-closed behavior.

    Returns dict with keys: ok, shipping_cents, status, reason.
    """
    if not isinstance(shipping_cfg, dict):
        shipping_cfg = {}
    if _is_missing_dims(dims, weight_oz):
        return _fail(STATUS_UNPRICEABLE_MISSING_DIMS, "missing dims/weight")

    assert_nonnegative_cents(int(weight_oz), "weight_oz")
    carrier_name, carrier_cfg = _resolve_carrier(carrier_hint, shipping_cfg)

    base = int(carrier_cfg.get("base_zone8_rate_cents", 0))
    packaging = int(shipping_cfg.get("packaging_cents_default", 0))
    surcharge = int(carrier_cfg.get("ship_surcharge_buffer_cents_default", 0))
    assert_nonnegative_cents(base, "base_zone8_rate_cents")
    assert_nonnegative_cents(packaging, "packaging_cents_default")
    assert_nonnegative_cents(surcharge, "ship_surcharge_buffer_cents_default")

    oversize = _oversize_implied(dims or {}, carrier_cfg)
    oversize_buffer = int(carrier_cfg.get("oversize_surcharge_buffer_cents", 0)) if oversize else 0
    assert_nonnegative_cents(oversize_buffer, "oversize_surcharge_buffer_cents")

    oversize_cfg = shipping_cfg.get("oversize", {})
    if not isinstance(oversize_cfg, dict):
        oversize_cfg = {}
    model_path = oversize_cfg.get("model_path") or oversize_cfg.get("model_file_path")
    if oversize:
        if not model_path or not isinstance(model_path, str):
            return _fail(STATUS_UNPRICEABLE_OVERSIZE_NO_MODEL, "oversize implied without model_path")
        if not Path(model_path).exists():
            return _fail(STATUS_UNPRICEABLE_OVERSIZE_NO_MODEL, f"oversize model path not found: {model_path}")

    total = base + packaging + surcharge + oversize_buffer
    return {
        "ok": True,
        "shipping_cents": total,
        "status": STATUS_OK,
        "reason": None,
        "components": {
            "carrier": carrier_name,
            "base_zone8_rate_cents": base,
            "packaging_cents": packaging,
            "ship_surcharge_buffer_cents": surcharge,
            "oversize_surcharge_buffer_cents": oversize_buffer,
        },
        "oversize_implied": oversize,
    }


def estimate_outbound_ship_cents_strict(
    *,
    dims: dict[str, Any] | None,
    weight_oz: int | None,
    carrier_hint: str | None,
    shipping_cfg: dict[str, Any],
    logger: Any = None,
) -> dict[str, Any]:
    """Worst-case shipping estimate for strict verifier."""
    del logger
    return estimate_shipping_cents(
        dims=dims,
        weight_oz=weight_oz,
        carrier_hint=carrier_hint,
        shipping_cfg=shipping_cfg,
    )


def estimate_outbound_ship_cents_solver(
    *,
    dims: dict[str, Any] | None,
    weight_oz: int | None,
    carrier_hint: str | None,
    shipping_cfg: dict[str, Any],
    logger: Any = None,
) -> dict[str, Any]:
    """Solver estimate (still conservative, shared with strict path)."""
    del logger
    return estimate_shipping_cents(
        dims=dims,
        weight_oz=weight_oz,
        carrier_hint=carrier_hint,
        shipping_cfg=shipping_cfg,
    )
