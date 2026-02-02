"""Tests for strict config loader with type enforcement."""

from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

from python.config.loader import Config, ConfigValidationError, load_config, validate_pct_field


def test_validate_pct_field_rejects_float():
    """Validate that float percentage values are rejected fail-closed."""
    with pytest.raises(TypeError) as exc_info:
        validate_pct_field(0.115, "test_pct")
    
    assert "must be string (not float)" in str(exc_info.value)
    assert "0.115" in str(exc_info.value)


def test_validate_pct_field_accepts_string():
    """Validate that string percentage values are accepted and converted to Decimal."""
    result = validate_pct_field("0.115", "test_pct")
    assert result == Decimal("0.115")
    assert isinstance(result, Decimal)


def test_validate_pct_field_accepts_int():
    """Validate that int percentage values are accepted and converted to Decimal."""
    result = validate_pct_field(0, "test_pct")
    assert result == Decimal("0")
    assert isinstance(result, Decimal)


def test_validate_pct_field_accepts_decimal():
    """Validate that Decimal percentage values are accepted."""
    result = validate_pct_field(Decimal("0.0165"), "test_pct")
    assert result == Decimal("0.0165")
    assert isinstance(result, Decimal)


def test_validate_pct_field_rejects_nan():
    """Validate that NaN is rejected."""
    with pytest.raises(ConfigValidationError) as exc_info:
        validate_pct_field("NaN", "test_pct")
    
    assert "must be finite" in str(exc_info.value)


def test_validate_pct_field_rejects_negative():
    """Validate that negative percentages are rejected."""
    with pytest.raises(ConfigValidationError) as exc_info:
        validate_pct_field("-0.05", "test_pct")
    
    assert "must be non-negative" in str(exc_info.value)


def test_load_config_with_float_percentage():
    """Test that config loader rejects float percentages in YAML."""
    with TemporaryDirectory() as tmpdir:
        config_dir = Path(tmpdir)
        
        # Write config with unquoted decimal (will be parsed as float)
        config_yaml = config_dir / "config.yaml"
        config_yaml.write_text("""
pricing:
  min_buffer_cents: 100
  max_sales_tax_rate_pct: 0.115
  other_fees_buffer_pct: 0.00
  intl_fee_pct_default: 0.0165

snapshot:
  stale_selective_minutes: 120
  stale_global_minutes: 360
  stale_action: SELL_STOP
""", encoding="utf-8")
        
        intl_fee_yaml = config_dir / "intl_fee.yaml"
        intl_fee_yaml.write_text("""
intl_fee:
  pct_default: "0.0165"
  assume_applies_when_buyer_country_unknown: true
""", encoding="utf-8")
        
        # Should fail because max_sales_tax_rate_pct is float
        with pytest.raises(TypeError) as exc_info:
            load_config(config_dir)
        
        assert "must be string (not float)" in str(exc_info.value)
        assert "max_sales_tax_rate_pct" in str(exc_info.value)


def test_load_config_missing_required_key():
    """Test that config loader fails on missing required keys."""
    with TemporaryDirectory() as tmpdir:
        config_dir = Path(tmpdir)
        
        # Write config missing stale_selective_minutes
        config_yaml = config_dir / "config.yaml"
        config_yaml.write_text("""
pricing:
  min_buffer_cents: 100
  max_sales_tax_rate_pct: "0.115"
  other_fees_buffer_pct: "0.00"
  intl_fee_pct_default: "0.0165"

snapshot:
  stale_global_minutes: 360
  stale_action: SELL_STOP
""", encoding="utf-8")
        
        intl_fee_yaml = config_dir / "intl_fee.yaml"
        intl_fee_yaml.write_text("""
intl_fee:
  pct_default: "0.0165"
  assume_applies_when_buyer_country_unknown: true
""", encoding="utf-8")
        
        with pytest.raises(ConfigValidationError) as exc_info:
            load_config(config_dir)
        
        assert "stale_selective_minutes" in str(exc_info.value)
        assert "Required key missing" in str(exc_info.value)


def test_load_config_valid():
    """Test that valid config with quoted percentages loads successfully."""
    with TemporaryDirectory() as tmpdir:
        config_dir = Path(tmpdir)
        
        config_yaml = config_dir / "config.yaml"
        config_yaml.write_text("""
pricing:
  min_buffer_cents: 100
  max_sales_tax_rate_pct: "0.115"
  other_fees_buffer_pct: "0.00"
  intl_fee_pct_default: "0.0165"

snapshot:
  stale_selective_minutes: 120
  stale_global_minutes: 360
  stale_action: SELL_STOP

scrape:
  hourly_budget_variants: 200

apply:
  safe_idle_allow_zero_counts: false

schema:
  snapshot_path: ci/schema_snapshot.sql

paths:
  fees_yaml: backend/config/fees.yaml

logging:
  redact_emails: true
""", encoding="utf-8")
        
        intl_fee_yaml = config_dir / "intl_fee.yaml"
        intl_fee_yaml.write_text("""
intl_fee:
  pct_default: "0.0165"
  assume_applies_when_buyer_country_unknown: true
""", encoding="utf-8")
        
        cfg = load_config(config_dir)
        
        # Verify structure
        assert isinstance(cfg, Config)
        assert cfg.pricing.min_buffer_cents == 100
        assert cfg.pricing.max_sales_tax_rate_pct == Decimal("0.115")
        assert cfg.pricing.other_fees_buffer_pct == Decimal("0.00")
        assert cfg.pricing.intl_fee_pct_default == Decimal("0.0165")
        
        assert cfg.snapshot.stale_selective_minutes == 120
        assert cfg.snapshot.stale_global_minutes == 360
        assert cfg.snapshot.stale_action == "SELL_STOP"
        
        assert cfg.intl_fee.pct_default == Decimal("0.0165")
        assert cfg.intl_fee.assume_applies_when_buyer_country_unknown is True


def test_load_config_intl_fee_pct_exact_value():
    """Test that intl_fee.pct_default must be exactly 0.0165."""
    with TemporaryDirectory() as tmpdir:
        config_dir = Path(tmpdir)
        
        config_yaml = config_dir / "config.yaml"
        config_yaml.write_text("""
pricing:
  min_buffer_cents: 100
  max_sales_tax_rate_pct: "0.115"
  other_fees_buffer_pct: "0.00"
  intl_fee_pct_default: "0.0165"

snapshot:
  stale_selective_minutes: 120
  stale_global_minutes: 360
  stale_action: SELL_STOP
""", encoding="utf-8")
        
        # Write intl_fee with wrong value
        intl_fee_yaml = config_dir / "intl_fee.yaml"
        intl_fee_yaml.write_text("""
intl_fee:
  pct_default: "0.02"
  assume_applies_when_buyer_country_unknown: true
""", encoding="utf-8")
        
        with pytest.raises(ConfigValidationError) as exc_info:
            load_config(config_dir)
        
        assert "must be exactly 0.0165" in str(exc_info.value)


def test_load_config_from_real_config_dir():
    """Test loading from actual backend/config directory."""
    # This tests integration with the real config files
    config_dir = Path(__file__).parent.parent.parent / "config"
    
    if not config_dir.exists():
        pytest.skip(f"Config directory not found: {config_dir}")
    
    cfg = load_config(config_dir)
    
    # Verify all percentages are Decimal
    assert isinstance(cfg.pricing.max_sales_tax_rate_pct, Decimal)
    assert isinstance(cfg.pricing.other_fees_buffer_pct, Decimal)
    assert isinstance(cfg.pricing.intl_fee_pct_default, Decimal)
    assert isinstance(cfg.intl_fee.pct_default, Decimal)
    
    # Verify exact intl fee value
    assert cfg.intl_fee.pct_default == Decimal("0.0165")
    
    # Verify staleness thresholds
    assert cfg.snapshot.stale_selective_minutes == 120  # 2 hours
    assert cfg.snapshot.stale_global_minutes == 360  # 6 hours
