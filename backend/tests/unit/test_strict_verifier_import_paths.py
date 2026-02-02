from python.apply import strict_verifier as apply_strict
from python.core import strict_verifier as core_strict


def test_strict_verifier_imports_reference_same_objects() -> None:
    assert apply_strict.verify_proposal_strict is core_strict.verify_proposal_strict
    assert apply_strict.StrictDecision is core_strict.StrictDecision
    assert apply_strict.STRICT_INTL_FEE_PCT == core_strict.STRICT_INTL_FEE_PCT
