"""Compatibility re-export of strict_verifier from core.

This module maintains backward compatibility for existing imports.
The canonical implementation is now at python.core.strict_verifier.
"""

from python.core.strict_verifier import (
    STRICT_INTL_FEE_PCT,
    StrictDecision,
    verify_proposal_strict,
)

__all__ = ["STRICT_INTL_FEE_PCT", "StrictDecision", "verify_proposal_strict"]
