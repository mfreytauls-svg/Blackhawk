"""Centralized config loader with strict type enforcement and fail-closed validation."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

import yaml


class ConfigValidationError(Exception):
    """Raised when config validation fails."""


def validate_pct_field(value: Any, field_name: str) -> Decimal:
    """
    Validate and convert a percentage field to Decimal.
    
    Rejects float types fail-closed. Only accepts string or int.
    Validates the result is not NaN or Infinity and is non-negative.
    """
    if isinstance(value, float):
        raise TypeError(
            f"{field_name} must be string (not float): got {value!r}. "
            f"Quote percentage values in YAML to avoid float parsing."
        )
    
    if isinstance(value, Decimal):
        pct_decimal = value
    elif isinstance(value, str):
        try:
            pct_decimal = Decimal(value)
        except (InvalidOperation, ValueError) as exc:
            raise ConfigValidationError(
                f"{field_name} must be a valid decimal string, got {value!r}"
            ) from exc
    elif isinstance(value, int):
        pct_decimal = Decimal(value)
    else:
        raise ConfigValidationError(
            f"{field_name} must be string or int, got {type(value).__name__}"
        )
    
    if pct_decimal.is_nan() or pct_decimal.is_infinite():
        raise ConfigValidationError(f"{field_name} must be finite, got {pct_decimal}")
    
    if pct_decimal < 0:
        raise ConfigValidationError(
            f"{field_name} must be non-negative, got {pct_decimal}"
        )
    
    return pct_decimal


def _get_nested(data: dict[str, Any], *keys: str, required: bool = True) -> Any:
    """Get nested dict value with dot-path keys."""
    value: Any = data
    for key in keys:
        if not isinstance(value, dict):
            if required:
                raise ConfigValidationError(
                    f"Expected dict at {'.'.join(keys[:keys.index(key)])}, got {type(value).__name__}"
                )
            return None
        if key not in value:
            if required:
                raise ConfigValidationError(f"Required key missing: {'.'.join(keys)}")
            return None
        value = value[key]
    return value


@dataclass(frozen=True)
class PricingConfig:
    """Pricing-related configuration."""
    min_buffer_cents: int
    max_sales_tax_rate_pct: Decimal
    other_fees_buffer_pct: Decimal
    intl_fee_pct_default: Decimal


@dataclass(frozen=True)
class SnapshotConfig:
    """Snapshot staleness configuration."""
    stale_selective_minutes: int
    stale_global_minutes: int
    stale_action: str


@dataclass(frozen=True)
class IntlFeeConfig:
    """International fee configuration."""
    pct_default: Decimal
    assume_applies_when_buyer_country_unknown: bool


@dataclass(frozen=True)
class Config:
    """Main configuration dataclass with strict type enforcement."""
    pricing: PricingConfig
    snapshot: SnapshotConfig
    intl_fee: IntlFeeConfig
    raw_config: dict[str, Any]
    raw_intl_fee: dict[str, Any]


def load_config(config_dir: str | Path) -> Config:
    """
    Load and validate all configuration files with fail-closed semantics.
    
    Args:
        config_dir: Path to config directory containing YAML files
    
    Returns:
        Validated Config dataclass
    
    Raises:
        ConfigValidationError: If any required key is missing or validation fails
        TypeError: If any percentage field is float instead of string
    """
    if isinstance(config_dir, str):
        config_dir = Path(config_dir)
    
    # Load main config
    config_yaml_path = config_dir / "config.yaml"
    if not config_yaml_path.exists():
        raise ConfigValidationError(f"Config file not found: {config_yaml_path}")
    
    with config_yaml_path.open("r", encoding="utf-8") as fh:
        config_data = yaml.safe_load(fh)
    
    if not isinstance(config_data, dict):
        raise ConfigValidationError("config.yaml must contain a dict")
    
    # Load intl_fee config
    intl_fee_yaml_path = config_dir / "intl_fee.yaml"
    if not intl_fee_yaml_path.exists():
        raise ConfigValidationError(f"Config file not found: {intl_fee_yaml_path}")
    
    with intl_fee_yaml_path.open("r", encoding="utf-8") as fh:
        intl_fee_data = yaml.safe_load(fh)
    
    if not isinstance(intl_fee_data, dict):
        raise ConfigValidationError("intl_fee.yaml must contain a dict")
    
    # Validate and extract pricing config
    min_buffer_cents = _get_nested(config_data, "pricing", "min_buffer_cents")
    if not isinstance(min_buffer_cents, int):
        raise ConfigValidationError(
            f"pricing.min_buffer_cents must be int, got {type(min_buffer_cents).__name__}"
        )
    
    max_sales_tax_rate_pct = validate_pct_field(
        _get_nested(config_data, "pricing", "max_sales_tax_rate_pct"),
        "pricing.max_sales_tax_rate_pct"
    )
    
    other_fees_buffer_pct = validate_pct_field(
        _get_nested(config_data, "pricing", "other_fees_buffer_pct"),
        "pricing.other_fees_buffer_pct"
    )
    
    intl_fee_pct_default = validate_pct_field(
        _get_nested(config_data, "pricing", "intl_fee_pct_default"),
        "pricing.intl_fee_pct_default"
    )
    
    pricing = PricingConfig(
        min_buffer_cents=min_buffer_cents,
        max_sales_tax_rate_pct=max_sales_tax_rate_pct,
        other_fees_buffer_pct=other_fees_buffer_pct,
        intl_fee_pct_default=intl_fee_pct_default,
    )
    
    # Validate and extract snapshot config
    stale_selective_minutes = _get_nested(config_data, "snapshot", "stale_selective_minutes")
    if not isinstance(stale_selective_minutes, int):
        raise ConfigValidationError(
            f"snapshot.stale_selective_minutes must be int, got {type(stale_selective_minutes).__name__}"
        )
    
    stale_global_minutes = _get_nested(config_data, "snapshot", "stale_global_minutes")
    if not isinstance(stale_global_minutes, int):
        raise ConfigValidationError(
            f"snapshot.stale_global_minutes must be int, got {type(stale_global_minutes).__name__}"
        )
    
    stale_action = _get_nested(config_data, "snapshot", "stale_action")
    if not isinstance(stale_action, str):
        raise ConfigValidationError(
            f"snapshot.stale_action must be str, got {type(stale_action).__name__}"
        )
    
    snapshot = SnapshotConfig(
        stale_selective_minutes=stale_selective_minutes,
        stale_global_minutes=stale_global_minutes,
        stale_action=stale_action,
    )
    
    # Validate and extract intl_fee config
    intl_fee_pct_default_from_intl = validate_pct_field(
        _get_nested(intl_fee_data, "intl_fee", "pct_default"),
        "intl_fee.pct_default"
    )
    
    assume_applies = _get_nested(
        intl_fee_data, "intl_fee", "assume_applies_when_buyer_country_unknown"
    )
    if not isinstance(assume_applies, bool):
        raise ConfigValidationError(
            f"intl_fee.assume_applies_when_buyer_country_unknown must be bool, got {type(assume_applies).__name__}"
        )
    
    intl_fee = IntlFeeConfig(
        pct_default=intl_fee_pct_default_from_intl,
        assume_applies_when_buyer_country_unknown=assume_applies,
    )
    
    # Validate that intl_fee_pct is exactly 0.0165 in strict settings
    if intl_fee.pct_default != Decimal("0.0165"):
        raise ConfigValidationError(
            f"intl_fee.pct_default must be exactly 0.0165, got {intl_fee.pct_default}"
        )
    
    return Config(
        pricing=pricing,
        snapshot=snapshot,
        intl_fee=intl_fee,
        raw_config=config_data,
        raw_intl_fee=intl_fee_data,
    )
