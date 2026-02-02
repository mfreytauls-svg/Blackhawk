"""
test_apply_gate_blocks_negative_enablement.py, deploy block tests
Generated: 2026-02-02T03:49:01.248739Z

Role
Ensures apply_gate refuses any apply plan that would enable a SKU with negative buffer, and sets qty 0 with THIN_BUFFER_SELL_STOP.

Inputs and outputs
- Assertions only.

Hard constraints
- No network.

Do
- Test proposed_price < strict_break_even + min_buffer triggers sell stop and blocks apply.

Do not
- Do not allow partial apply when any SKU violates invariant.

Estimated implementation size
- Target: ~320 lines (excluding tests, comments)

Notes
- All timestamps are UTC.
- All DB queries must be parameterized.
- No SELECT * anywhere.
- Prefer created_at_utc, fallback posted_at_utc, never id for time ordering.
- Fail fast on schema drift, zero-row anomalies, or strict verifier failures.
"""
