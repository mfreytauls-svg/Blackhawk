"""
pricing_solver.py, proposal solver
Generated: 2026-02-02T03:49:01.248739Z

Role
Computes proposed_price_cents given cost, shipping estimate, fees, reserves, and desired margins. Must be compatible with strict verifier but strict verifier remains independent.

Inputs and outputs
- Inputs: variant state, effective_cost_cents, shipping estimate breakdown, category fee schedule outputs, reserve config, ad pct from listing state.
- Outputs: proposal dict including proposed_price_cents, fee_basis_cents, net_proceeds_cents estimate, and all intermediate components.

Hard constraints
- Deterministic, stable rounding.
- No side effects.

Do
- Implement solver that proposes price, then yields structured proposal breakdown.
- Optionally include intl fee in solver, strict verifier always includes it.
- If any required input missing, fail closed, return no proposal and attach status code.
- Never allow a proposal that would pass solver but fail strict verifier to be enabled, strict verifier blocks at apply time.

Do not
- Do not import strict_verifier.py into solver.
- Do not assume category fees without mapping.
- Do not update DB or call eBay from here.

Estimated implementation size
- Target: ~520 lines (excluding tests, comments)

Notes
- All timestamps are UTC.
- All DB queries must be parameterized.
- No SELECT * anywhere.
- Prefer created_at_utc, fallback posted_at_utc, never id for time ordering.
- Fail fast on schema drift, zero-row anomalies, or strict verifier failures.
"""
