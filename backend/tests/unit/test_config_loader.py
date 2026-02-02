from decimal import Decimal
from pathlib import Path
from textwrap import dedent

import pytest
import yaml

from python.config.loader import ConfigError, load_app_config


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def _write_config_dir(repo_root: Path, *, max_sales_tax_rate_pct: str = '"0.115"', include_pricing: bool = True) -> Path:
    config_dir = repo_root / "backend" / "config"
    config_dir.mkdir(parents=True, exist_ok=True)
    (repo_root / "ci").mkdir(parents=True, exist_ok=True)
    (repo_root / "ci" / "schema_snapshot.sql").write_text("-- stub", encoding="utf-8")

    config_lines: list[str] = []
    if include_pricing:
        config_lines.extend(
            [
                "pricing:",
                "  min_buffer_cents: 100",
                f"  max_sales_tax_rate_pct: {max_sales_tax_rate_pct}",
                '  other_fees_buffer_pct: "0.00"',
                '  intl_fee_pct_default: "0.0165"',
                "",
            ]
        )

    config_lines.extend(
        [
            "snapshot:",
            "  stale_selective_minutes: 120",
            "  stale_global_minutes: 360",
            "  stale_action: SELL_STOP",
            "",
            "scrape:",
            "  hourly_budget_variants: 200",
            "  selection_policy: risk_scored",
            "",
            "apply:",
            "  safe_idle_allow_zero_counts: false",
            "  idempotency_enabled: true",
            "",
            "schema:",
            "  snapshot_path: ci/schema_snapshot.sql",
            "",
            "paths:",
            "  fees_yaml: backend/config/fees.yaml",
            "",
            "logging:",
            "  redact_emails: true",
            "  log_level: INFO",
            "",
        ]
    )
    config_yaml = "\n".join(config_lines)
    (config_dir / "config.yaml").write_text(config_yaml, encoding="utf-8")

    fees_yaml = dedent(
        """
        categories:
          electronics:
            tiers:
              - up_to_fee_basis_cents: null
                fvf_pct: "0.13"
                cap_cents: null
            per_order_fee_cents: 30

        defaults:
          require_mapping: true
        """
    ).lstrip()
    (config_dir / "fees.yaml").write_text(fees_yaml, encoding="utf-8")

    reserves_yaml = dedent(
        """
        defaults:
          reserve_pct_cost: "0.10"
          reserve_pct_sale: "0.02"
          expected_return_event_cents: 0
        """
    ).lstrip()
    (config_dir / "reserves.yaml").write_text(reserves_yaml, encoding="utf-8")

    shipping_yaml = dedent(
        """
        packaging_cents_default: 50

        carriers:
          ups_ground:
            base_zone8_rate_cents: 1200
            ship_surcharge_buffer_cents_default: 500
            oversize_surcharge_buffer_cents: 1500
            oversize_rules:
              length_plus_girth_max_in: 130

        oversize:
          model_version: "v1"
          fail_closed_without_model: true
        """
    ).lstrip()
    (config_dir / "shipping.yaml").write_text(shipping_yaml, encoding="utf-8")

    intl_fee_yaml = dedent(
        """
        intl_fee:
          pct_default: "0.0165"
          assume_applies_when_buyer_country_unknown: true
        """
    ).lstrip()
    (config_dir / "intl_fee.yaml").write_text(intl_fee_yaml, encoding="utf-8")

    return config_dir


def test_yaml_pct_values_are_strings() -> None:
    repo_root = _repo_root()
    config = yaml.safe_load((repo_root / "backend" / "config" / "config.yaml").read_text(encoding="utf-8"))
    fees = yaml.safe_load((repo_root / "backend" / "config" / "fees.yaml").read_text(encoding="utf-8"))
    reserves = yaml.safe_load((repo_root / "backend" / "config" / "reserves.yaml").read_text(encoding="utf-8"))
    intl_fee = yaml.safe_load((repo_root / "backend" / "config" / "intl_fee.yaml").read_text(encoding="utf-8"))

    assert isinstance(config["pricing"]["max_sales_tax_rate_pct"], str)
    assert isinstance(config["pricing"]["other_fees_buffer_pct"], str)
    assert isinstance(config["pricing"]["intl_fee_pct_default"], str)
    assert isinstance(fees["categories"]["electronics"]["tiers"][0]["fvf_pct"], str)
    assert isinstance(reserves["defaults"]["reserve_pct_cost"], str)
    assert isinstance(reserves["defaults"]["reserve_pct_sale"], str)
    assert isinstance(intl_fee["intl_fee"]["pct_default"], str)


def test_config_loader_parses_decimal_strings() -> None:
    repo_root = _repo_root()
    cfg = load_app_config(repo_root / "backend" / "config")
    assert cfg.pricing.max_sales_tax_rate_pct == Decimal("0.115")
    assert cfg.pricing.other_fees_buffer_pct == Decimal("0.00")
    assert cfg.intl_fee.pct_default == Decimal("0.0165")
    assert cfg.pricing.intl_fee_pct_default == Decimal("0.0165")


def test_config_loader_rejects_float_pct(tmp_path: Path) -> None:
    config_dir = _write_config_dir(tmp_path, max_sales_tax_rate_pct="0.115")
    with pytest.raises(ConfigError, match="max_sales_tax_rate_pct"):
        load_app_config(config_dir)


def test_config_loader_fails_on_missing_required_key(tmp_path: Path) -> None:
    config_dir = _write_config_dir(tmp_path, include_pricing=False)
    with pytest.raises(ConfigError, match="pricing"):
        load_app_config(config_dir)


def test_config_loader_intl_fee_pct_default_exact() -> None:
    repo_root = _repo_root()
    cfg = load_app_config(repo_root / "backend" / "config")
    assert cfg.pricing.intl_fee_pct_default == Decimal("0.0165")
    assert cfg.intl_fee.pct_default == Decimal("0.0165")


def test_config_loader_staleness_thresholds_match_expected() -> None:
    repo_root = _repo_root()
    cfg = load_app_config(repo_root / "backend" / "config")
    assert cfg.snapshot.stale_selective_minutes == 120
    assert cfg.snapshot.stale_global_minutes == 360
