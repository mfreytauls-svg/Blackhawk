"""Tests for strict_verifier location normalization and import equivalence."""

from python.apply.strict_verifier import (
    STRICT_INTL_FEE_PCT as apply_intl_fee_pct,
    StrictDecision as ApplyStrictDecision,
    verify_proposal_strict as apply_verify,
)
from python.core.strict_verifier import (
    STRICT_INTL_FEE_PCT as core_intl_fee_pct,
    StrictDecision as CoreStrictDecision,
    verify_proposal_strict as core_verify,
)


def test_verify_proposal_strict_import_equivalence():
    """Test that both import paths reference the same verify_proposal_strict function."""
    assert core_verify is apply_verify, (
        "verify_proposal_strict from python.core.strict_verifier and "
        "python.apply.strict_verifier must reference the same function"
    )


def test_strict_decision_import_equivalence():
    """Test that both import paths reference the same StrictDecision class."""
    assert CoreStrictDecision is ApplyStrictDecision, (
        "StrictDecision from python.core.strict_verifier and "
        "python.apply.strict_verifier must reference the same class"
    )


def test_strict_intl_fee_pct_import_equivalence():
    """Test that both import paths reference the same STRICT_INTL_FEE_PCT constant."""
    assert core_intl_fee_pct is apply_intl_fee_pct, (
        "STRICT_INTL_FEE_PCT from python.core.strict_verifier and "
        "python.apply.strict_verifier must reference the same constant"
    )
    
    # Verify the value is exactly 0.0165
    from decimal import Decimal
    assert core_intl_fee_pct == Decimal("0.0165")
    assert apply_intl_fee_pct == Decimal("0.0165")
