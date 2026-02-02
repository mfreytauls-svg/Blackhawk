- Strict verifier is pessimistic and independent.
- NEVER enable qty>0 if strict_buffer_cents < min_buffer_cents.
- NEVER enable qty>0 if strict_buffer_cents < 0.
- Apply run must abort if any negative-buffer enablement would occur.
- Strict verifier must assume intl fee ALWAYS: intl_fee_pct_default = 0.0165.
- Reserves formula must be EXACT:
  reserves_cents = max(
    ceil(effective_cost_cents * reserve_pct_cost),
    ceil(fee_basis_cents * reserve_pct_sale) + expected_return_event_cents
  )
- Stale snapshot policy is SELL-STOP:
  - > 6h global sell-stop (qty=0, no price updates)
  - > 2h selective sell-stop using last_known strict metrics
- Fail closed on: missing fee mapping, missing oversize model when oversize implied, missing schema, missing dims/weight, non-USD listings.
- Cents-only math, deterministic rounding, ceil for pct components, UTC timestamps only.
- SQL discipline: no SELECT *, explicit columns, parameterized queries, validate via information_schema, prefer created_at_utc then posted_at_utc, never id for dates.
- Companion rule:
  - DO NOT edit any existing .__ai__.txt files.
  - DO NOT create companion files for companion files.
  - Every non-companion file must have exactly one companion next to it.
