"""Typed configuration loader and validation with fail-closed guarantees."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from python.core.fee_schedule import FeeSchedule

try:
    import yaml
except ModuleNotFoundError:  # pragma: no cover - handled by preflight dependency checks
    yaml = None


class ConfigError(RuntimeError):
    """Raised when configuration is missing or invalid."""


@dataclass(frozen=True)
class PricingConfig:
    min_buffer_cents: int
    max_sales_tax_rate_pct: Decimal
    other_fees_buffer_pct: Decimal
    intl_fee_pct_default: Decimal


@dataclass(frozen=True)
class SnapshotConfig:
    stale_selective_minutes: int
    stale_global_minutes: int
    stale_action: str


@dataclass(frozen=True)
class ScrapeConfig:
    hourly_budget_variants: int
    selection_policy: str


@dataclass(frozen=True)
class ApplyConfig:
    safe_idle_allow_zero_counts: bool
    idempotency_enabled: bool


@dataclass(frozen=True)
class SchemaConfig:
    snapshot_path: str


@dataclass(frozen=True)
class PathsConfig:
    fees_yaml: str


@dataclass(frozen=True)
class LoggingConfig:
    redact_emails: bool
    log_level: str


@dataclass(frozen=True)
class ReservesDefaults:
    reserve_pct_cost: Decimal
    reserve_pct_sale: Decimal
    expected_return_event_cents: int


@dataclass(frozen=True)
class ReservesConfig:
    defaults: ReservesDefaults
    by_category: dict[str, ReservesDefaults]


@dataclass(frozen=True)
class CarrierOversizeRules:
    length_plus_girth_max_in: int | None


@dataclass(frozen=True)
class CarrierConfig:
    base_zone8_rate_cents: int
    ship_surcharge_buffer_cents_default: int
    oversize_surcharge_buffer_cents: int
    oversize_rules: CarrierOversizeRules


@dataclass(frozen=True)
class OversizeConfig:
    model_version: str | None
    fail_closed_without_model: bool


@dataclass(frozen=True)
class ShippingConfig:
    packaging_cents_default: int
    carriers: dict[str, CarrierConfig]
    oversize: OversizeConfig


@dataclass(frozen=True)
class IntlFeeConfig:
    pct_default: Decimal
    assume_applies_when_buyer_country_unknown: bool


@dataclass(frozen=True)
class AppConfig:
    pricing: PricingConfig
    snapshot: SnapshotConfig
    scrape: ScrapeConfig
    apply: ApplyConfig
    schema: SchemaConfig
    paths: PathsConfig
    logging: LoggingConfig
    fee_schedule: FeeSchedule
    reserves: ReservesConfig
    shipping: ShippingConfig
    intl_fee: IntlFeeConfig


def _load_yaml(path: Path, label: str) -> dict[str, Any]:
    if yaml is None:
        raise ConfigError("PyYAML is required to load configuration")
    if not path.exists():
        raise ConfigError(f"missing {label} at {path}")
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ConfigError(f"{label} must load to a mapping")
    return data


def _validate_utc_fields(value: Any, path: str) -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            child_path = f"{path}.{key}" if path else key
            if key.endswith("_utc"):
                if not isinstance(child, str):
                    raise ConfigError(f"{child_path} must be a UTC timestamp string")
                raw = child.strip()
                if not raw:
                    raise ConfigError(f"{child_path} must be a UTC timestamp string")
                normalized = raw.replace("Z", "+00:00")
                try:
                    parsed = datetime.fromisoformat(normalized)
                except ValueError as exc:
                    raise ConfigError(f"{child_path} must be a UTC timestamp string") from exc
                if parsed.tzinfo is None or parsed.utcoffset() != timezone.utc.utcoffset(parsed):
                    raise ConfigError(f"{child_path} must be UTC (offset +00:00)")
            else:
                _validate_utc_fields(child, child_path)
    elif isinstance(value, list):
        for idx, child in enumerate(value):
            _validate_utc_fields(child, f"{path}[{idx}]")


def _require_mapping(value: Any, path: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ConfigError(f"{path} must be a mapping")
    return value


def _require_str(value: Any, path: str) -> str:
    if not isinstance(value, str):
        raise ConfigError(f"{path} must be a string")
    raw = value.strip()
    if not raw:
        raise ConfigError(f"{path} must be a non-empty string")
    return raw


def _require_bool(value: Any, path: str) -> bool:
    if not isinstance(value, bool):
        raise ConfigError(f"{path} must be a boolean")
    return value


def _require_int(value: Any, path: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ConfigError(f"{path} must be an int")
    return value


def _require_int_or_none(value: Any, path: str) -> int | None:
    if value is None:
        return None
    return _require_int(value, path)


def _require_decimal_pct(value: Any, path: str) -> Decimal:
    if isinstance(value, bool):
        raise ConfigError(f"{path} must be a decimal string")
    if isinstance(value, float):
        raise ConfigError(f"{path} must not be float")
    if isinstance(value, Decimal):
        pct = value
    elif isinstance(value, str):
        raw = value.strip()
        if not raw:
            raise ConfigError(f"{path} must be a non-empty decimal string")
        try:
            pct = Decimal(raw)
        except (InvalidOperation, ValueError) as exc:
            raise ConfigError(f"{path} must be a decimal string") from exc
    else:
        raise ConfigError(f"{path} must be a decimal string")

    if pct.is_nan() or pct.is_infinite():
        raise ConfigError(f"{path} must be a finite decimal")
    if pct < 0:
        raise ConfigError(f"{path} must be nonnegative")
    return pct


def _require_key(data: dict[str, Any], path: str) -> Any:
    current: Any = data
    parts = path.split(".")
    walked: list[str] = []
    for part in parts:
        if not isinstance(current, dict):
            parent_path = ".".join(walked) or "config"
            raise ConfigError(f"{parent_path} must be a mapping")
        if part not in current:
            missing_path = ".".join([*walked, part])
            raise ConfigError(f"missing required config key {missing_path}")
        current = current[part]
        walked.append(part)
    return current


def _parse_pricing(cfg: dict[str, Any]) -> PricingConfig:
    min_buffer = _require_int(_require_key(cfg, "pricing.min_buffer_cents"), "pricing.min_buffer_cents")
    max_sales_tax_rate_pct = _require_decimal_pct(
        _require_key(cfg, "pricing.max_sales_tax_rate_pct"),
        "pricing.max_sales_tax_rate_pct",
    )
    other_fees_buffer_pct = _require_decimal_pct(
        _require_key(cfg, "pricing.other_fees_buffer_pct"),
        "pricing.other_fees_buffer_pct",
    )
    intl_fee_pct_default = _require_decimal_pct(
        _require_key(cfg, "pricing.intl_fee_pct_default"),
        "pricing.intl_fee_pct_default",
    )
    return PricingConfig(
        min_buffer_cents=min_buffer,
        max_sales_tax_rate_pct=max_sales_tax_rate_pct,
        other_fees_buffer_pct=other_fees_buffer_pct,
        intl_fee_pct_default=intl_fee_pct_default,
    )


def _parse_snapshot(cfg: dict[str, Any]) -> SnapshotConfig:
    stale_selective = _require_int(_require_key(cfg, "snapshot.stale_selective_minutes"), "snapshot.stale_selective_minutes")
    stale_global = _require_int(_require_key(cfg, "snapshot.stale_global_minutes"), "snapshot.stale_global_minutes")
    stale_action = _require_str(_require_key(cfg, "snapshot.stale_action"), "snapshot.stale_action")
    if stale_selective != 120:
        raise ConfigError("snapshot.stale_selective_minutes must be 120")
    if stale_global != 360:
        raise ConfigError("snapshot.stale_global_minutes must be 360")
    return SnapshotConfig(
        stale_selective_minutes=stale_selective,
        stale_global_minutes=stale_global,
        stale_action=stale_action,
    )


def _parse_scrape(cfg: dict[str, Any]) -> ScrapeConfig:
    hourly_budget = _require_int(_require_key(cfg, "scrape.hourly_budget_variants"), "scrape.hourly_budget_variants")
    selection_policy = _require_str(_require_key(cfg, "scrape.selection_policy"), "scrape.selection_policy")
    return ScrapeConfig(hourly_budget_variants=hourly_budget, selection_policy=selection_policy)


def _parse_apply(cfg: dict[str, Any]) -> ApplyConfig:
    safe_idle = _require_bool(_require_key(cfg, "apply.safe_idle_allow_zero_counts"), "apply.safe_idle_allow_zero_counts")
    idempotency_enabled = _require_bool(_require_key(cfg, "apply.idempotency_enabled"), "apply.idempotency_enabled")
    return ApplyConfig(safe_idle_allow_zero_counts=safe_idle, idempotency_enabled=idempotency_enabled)


def _parse_schema(cfg: dict[str, Any], repo_root: Path) -> SchemaConfig:
    snapshot_path = _require_str(_require_key(cfg, "schema.snapshot_path"), "schema.snapshot_path")
    resolved = Path(snapshot_path)
    if not resolved.is_absolute():
        resolved = repo_root / resolved
    if not resolved.exists():
        raise ConfigError(f"schema.snapshot_path not found at {resolved}")
    return SchemaConfig(snapshot_path=str(resolved))


def _parse_paths(cfg: dict[str, Any]) -> PathsConfig:
    fees_yaml = _require_str(_require_key(cfg, "paths.fees_yaml"), "paths.fees_yaml")
    return PathsConfig(fees_yaml=fees_yaml)


def _parse_logging(cfg: dict[str, Any]) -> LoggingConfig:
    redact_emails = _require_bool(_require_key(cfg, "logging.redact_emails"), "logging.redact_emails")
    log_level = _require_str(_require_key(cfg, "logging.log_level"), "logging.log_level")
    return LoggingConfig(redact_emails=redact_emails, log_level=log_level)


def _parse_fee_schedule(data: dict[str, Any]) -> FeeSchedule:
    categories = _require_mapping(data.get("categories"), "fees.categories")
    defaults = _require_mapping(data.get("defaults"), "fees.defaults")
    require_mapping = _require_bool(defaults.get("require_mapping"), "fees.defaults.require_mapping")

    normalized_categories: dict[str, Any] = {}
    for category_key, category in categories.items():
        if not isinstance(category, dict):
            raise ConfigError(f"fees.categories.{category_key} must be a mapping")
        tiers = category.get("tiers")
        if not isinstance(tiers, list) or not tiers:
            raise ConfigError(f"fees.categories.{category_key}.tiers must be a non-empty list")
        normalized_tiers: list[dict[str, Any]] = []
        for idx, tier in enumerate(tiers):
            if not isinstance(tier, dict):
                raise ConfigError(f"fees.categories.{category_key}.tiers[{idx}] must be a mapping")
            fvf_pct = _require_decimal_pct(tier.get("fvf_pct"), f"fees.categories.{category_key}.tiers[{idx}].fvf_pct")
            up_to_fee_basis_cents = _require_int_or_none(
                tier.get("up_to_fee_basis_cents"),
                f"fees.categories.{category_key}.tiers[{idx}].up_to_fee_basis_cents",
            )
            cap_cents = _require_int_or_none(
                tier.get("cap_cents"),
                f"fees.categories.{category_key}.tiers[{idx}].cap_cents",
            )
            normalized_tiers.append(
                {
                    "up_to_fee_basis_cents": up_to_fee_basis_cents,
                    "fvf_pct": fvf_pct,
                    "cap_cents": cap_cents,
                }
            )
        per_order_fee_cents = _require_int(
            category.get("per_order_fee_cents", 0),
            f"fees.categories.{category_key}.per_order_fee_cents",
        )
        normalized_categories[category_key] = {
            "tiers": normalized_tiers,
            "per_order_fee_cents": per_order_fee_cents,
        }

    normalized = {"categories": normalized_categories, "defaults": {"require_mapping": require_mapping}}
    return FeeSchedule(normalized)


def _parse_reserves(data: dict[str, Any]) -> ReservesConfig:
    defaults = _require_mapping(data.get("defaults"), "reserves.defaults")
    defaults_cfg = ReservesDefaults(
        reserve_pct_cost=_require_decimal_pct(defaults.get("reserve_pct_cost"), "reserves.defaults.reserve_pct_cost"),
        reserve_pct_sale=_require_decimal_pct(defaults.get("reserve_pct_sale"), "reserves.defaults.reserve_pct_sale"),
        expected_return_event_cents=_require_int(
            defaults.get("expected_return_event_cents"),
            "reserves.defaults.expected_return_event_cents",
        ),
    )
    by_category_raw = data.get("by_category", {})
    if not isinstance(by_category_raw, dict):
        raise ConfigError("reserves.by_category must be a mapping")
    by_category: dict[str, ReservesDefaults] = {}
    for category_key, override in by_category_raw.items():
        if not isinstance(override, dict):
            raise ConfigError(f"reserves.by_category.{category_key} must be a mapping")
        reserve_pct_cost = _require_decimal_pct(
            override.get("reserve_pct_cost", defaults_cfg.reserve_pct_cost),
            f"reserves.by_category.{category_key}.reserve_pct_cost",
        )
        reserve_pct_sale = _require_decimal_pct(
            override.get("reserve_pct_sale", defaults_cfg.reserve_pct_sale),
            f"reserves.by_category.{category_key}.reserve_pct_sale",
        )
        expected_event = _require_int(
            override.get("expected_return_event_cents", defaults_cfg.expected_return_event_cents),
            f"reserves.by_category.{category_key}.expected_return_event_cents",
        )
        by_category[category_key] = ReservesDefaults(
            reserve_pct_cost=reserve_pct_cost,
            reserve_pct_sale=reserve_pct_sale,
            expected_return_event_cents=expected_event,
        )
    return ReservesConfig(defaults=defaults_cfg, by_category=by_category)


def _parse_shipping(data: dict[str, Any]) -> ShippingConfig:
    packaging = _require_int(data.get("packaging_cents_default"), "shipping.packaging_cents_default")
    carriers_raw = _require_mapping(data.get("carriers"), "shipping.carriers")
    if not carriers_raw:
        raise ConfigError("shipping.carriers must be non-empty")
    carriers: dict[str, CarrierConfig] = {}
    for carrier_name, carrier_cfg in carriers_raw.items():
        if not isinstance(carrier_cfg, dict):
            raise ConfigError(f"shipping.carriers.{carrier_name} must be a mapping")
        oversize_rules_raw = carrier_cfg.get("oversize_rules", {})
        if not isinstance(oversize_rules_raw, dict):
            raise ConfigError(f"shipping.carriers.{carrier_name}.oversize_rules must be a mapping")
        oversize_rules = CarrierOversizeRules(
            length_plus_girth_max_in=_require_int_or_none(
                oversize_rules_raw.get("length_plus_girth_max_in"),
                f"shipping.carriers.{carrier_name}.oversize_rules.length_plus_girth_max_in",
            )
        )
        carriers[carrier_name] = CarrierConfig(
            base_zone8_rate_cents=_require_int(
                carrier_cfg.get("base_zone8_rate_cents"),
                f"shipping.carriers.{carrier_name}.base_zone8_rate_cents",
            ),
            ship_surcharge_buffer_cents_default=_require_int(
                carrier_cfg.get("ship_surcharge_buffer_cents_default"),
                f"shipping.carriers.{carrier_name}.ship_surcharge_buffer_cents_default",
            ),
            oversize_surcharge_buffer_cents=_require_int(
                carrier_cfg.get("oversize_surcharge_buffer_cents", 0),
                f"shipping.carriers.{carrier_name}.oversize_surcharge_buffer_cents",
            ),
            oversize_rules=oversize_rules,
        )
    oversize_raw = _require_mapping(data.get("oversize"), "shipping.oversize")
    model_version_raw = oversize_raw.get("model_version")
    model_version = None if model_version_raw is None else _require_str(model_version_raw, "shipping.oversize.model_version")
    oversize = OversizeConfig(
        model_version=model_version,
        fail_closed_without_model=_require_bool(
            oversize_raw.get("fail_closed_without_model"),
            "shipping.oversize.fail_closed_without_model",
        ),
    )
    return ShippingConfig(packaging_cents_default=packaging, carriers=carriers, oversize=oversize)


def _parse_intl_fee(data: dict[str, Any]) -> IntlFeeConfig:
    intl_fee_raw = _require_mapping(data.get("intl_fee"), "intl_fee")
    pct_default = _require_decimal_pct(intl_fee_raw.get("pct_default"), "intl_fee.pct_default")
    assume_applies = _require_bool(
        intl_fee_raw.get("assume_applies_when_buyer_country_unknown"),
        "intl_fee.assume_applies_when_buyer_country_unknown",
    )
    return IntlFeeConfig(pct_default=pct_default, assume_applies_when_buyer_country_unknown=assume_applies)


def load_app_config(config_dir: Path) -> AppConfig:
    config_dir = Path(config_dir).resolve()
    repo_root = config_dir.parent.parent
    config_yaml = _load_yaml(config_dir / "config.yaml", "config.yaml")
    _validate_utc_fields(config_yaml, "config")
    pricing = _parse_pricing(config_yaml)
    snapshot = _parse_snapshot(config_yaml)
    scrape = _parse_scrape(config_yaml)
    apply_cfg = _parse_apply(config_yaml)
    schema = _parse_schema(config_yaml, repo_root)
    paths = _parse_paths(config_yaml)
    logging = _parse_logging(config_yaml)

    fees_path = Path(paths.fees_yaml)
    if not fees_path.is_absolute():
        fees_path = repo_root / fees_path
    fees_yaml = _load_yaml(fees_path, "fees.yaml")
    _validate_utc_fields(fees_yaml, "fees")
    fee_schedule = _parse_fee_schedule(fees_yaml)

    reserves_yaml = _load_yaml(config_dir / "reserves.yaml", "reserves.yaml")
    _validate_utc_fields(reserves_yaml, "reserves")
    reserves = _parse_reserves(reserves_yaml)

    shipping_yaml = _load_yaml(config_dir / "shipping.yaml", "shipping.yaml")
    _validate_utc_fields(shipping_yaml, "shipping")
    shipping = _parse_shipping(shipping_yaml)

    intl_fee_yaml = _load_yaml(config_dir / "intl_fee.yaml", "intl_fee.yaml")
    _validate_utc_fields(intl_fee_yaml, "intl_fee")
    intl_fee = _parse_intl_fee(intl_fee_yaml)

    if pricing.intl_fee_pct_default != Decimal("0.0165"):
        raise ConfigError("pricing.intl_fee_pct_default must be 0.0165")
    if intl_fee.pct_default != Decimal("0.0165"):
        raise ConfigError("intl_fee.pct_default must be 0.0165")

    return AppConfig(
        pricing=pricing,
        snapshot=snapshot,
        scrape=scrape,
        apply=apply_cfg,
        schema=schema,
        paths=paths,
        logging=logging,
        fee_schedule=fee_schedule,
        reserves=reserves,
        shipping=shipping,
        intl_fee=intl_fee,
    )


def validate_config_dir(config_dir: Path) -> AppConfig:
    """Load and validate configuration in one fail-closed step."""
    return load_app_config(config_dir)


def validate_only(config_dir: Path) -> str:
    config = load_app_config(config_dir)
    return (
        "validated_config=ok "
        f"stale_selective_minutes={config.snapshot.stale_selective_minutes} "
        f"stale_global_minutes={config.snapshot.stale_global_minutes} "
        f"intl_fee_pct={config.intl_fee.pct_default} "
        f"pricing_max_sales_tax_rate_pct={config.pricing.max_sales_tax_rate_pct} "
        f"pricing_other_fees_buffer_pct={config.pricing.other_fees_buffer_pct} "
        f"pricing_intl_fee_pct_default={config.pricing.intl_fee_pct_default}"
    )


def _main() -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Validate config YAMLs and pct types.")
    parser.add_argument("--config-dir", default="config", help="Path to config directory")
    args = parser.parse_args()

    print(validate_only(Path(args.config_dir)))
    return 0


if __name__ == "__main__":  # pragma: no cover - CLI entrypoint
    raise SystemExit(_main())
