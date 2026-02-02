LMCC v4.1, file contract
Generated: 2026-02-02T03:53:52Z

File: docs/spec/LMCC_v4_1_plan.md
Language: markdown
Estimated size target: 500 to 1200 lines
Owner: product, eng

Role
- Authoritative spec for LMCC v4.1. This is the single source of truth for money safety rules and apply gating.

Non negotiables that apply everywhere
- Never enable selling if strict verifier says loss or thin buffer.
- Always assume eBay international fee risk when buyer registered country is unknown at pricing time.
- Fail closed on missing category mapping, missing oversize model, or schema drift.
- Prefer UTC timestamps. Store *_at_utc, never local time.
- Do not use SELECT *. Use explicit column lists and explicit mappings.
- Parameterize all SQL. Sanitize all inputs.
- Prefer created_at_utc, then posted_at_utc, never id for dates.
- Fail fast on SQL errors. No silent fallbacks that change money results.
- Log mismatches with stable error codes. Block deploy on zero counts, schema drift, or any enabled SKU with negative buffer.

What this file should do
- Define the behavior, invariants, and boundaries for this component.
- Provide enough detail that another engineer can implement correctly without guessing.
- Define failure modes, statuses, and exactly what gets logged.

What this file must not do
- Must not invent buyer metadata that is unknown at listing time.
- Must not “reduce risk” by removing worst case fees in strict mode.
- Must not reimplement strict verifier logic inside the solver, keep separation.

Inputs
- Policy decisions, platform constraints, eBay fee rules, scrape budget limits

Outputs
- Implementation grade, unambiguous rules for backend, frontend, ops, and CI

Should do
- Define all cents based terms and exact formulas.
- Define strict verifier assumptions and fail closed behavior.
- Define stale sell stop thresholds and statuses.
- Define category fee mapping requirements and validator job.

Should not do
- Must not contain vague language like 'roughly' or 'should probably'.
- Must not allow config knobs that contradict scrape budget math.

Tests required
- Spec consistency checks in CI, optional

Logging required
- N/A

Authoritative statuses
- APPROVED
- STALE_SNAPSHOT_SELL_STOP
- THIN_BUFFER_SELL_STOP
- UNPRICEABLE_OVERSIZE_NO_MODEL
- REQUIRES_CATEGORY_MAP
- SCHEMA_DRIFT_BLOCK
- CALC_MISMATCH_BLOCK
- STRICT_VERIFIER_REJECT_BLOCK

Authoritative error codes
- EWD-APPLY-001 apply started
- EWD-APPLY-010 calc mismatch
- EWD-APPLY-020 strict verifier reject
- EWD-APPLY-021 thin buffer sell stop
- EWD-APPLY-030 stale snapshot sell stop
- EWD-APPLY-040 schema drift block
- EWD-SNAP-010 snapshot created
- EWD-SNAP-020 scrape budget enforced
- EWD-FEE-010 category mapping missing
- EWD-SHIP-010 oversize no model


System intent
- Maintain listings alive, but never allow selling at a loss.
- Treat “US shipping only” as risk reduction, not risk elimination, because buyer registered country can trigger international fee.
- Enforce hard safety rules in an apply gate that cannot be bypassed by solver mistakes.

Core invariants
- Strict verifier is the authoritative floor, independent of solver logic.
- Strict verifier must include worst case international fee cents unconditionally.
- Strict verifier must include dual basis reserves.
- Stale snapshot behavior is SELL STOP, not SAFE HOLD, and it must set quantity to 0.
- Missing category mapping is fail closed, quantity 0, status REQUIRES_CATEGORY_MAP.
- Oversize without a model is fail closed, quantity 0, status UNPRICEABLE_OVERSIZE_NO_MODEL.
- Refresh budget is exact per hour, no fantasy fraction config, and logs must publish rotation math.

Money model canonical variables, cents only
- effective_cost_cents: includes COGS plus inbound freight plus packaging if you treat packaging as cost, config decides.
- fee_basis_cents: total amount of sale used by eBay to compute fees. Conservative strict mode: include tax.
- intl_fee_pct_default: 0.0165, used in strict mode always.
- intl_fee_cents: ceil(fee_basis_cents * intl_fee_pct_default), always subtracted in strict verifier.
- reserves_cents: max(cost basis reserve, sale basis reserve) plus expected return event cents.

Strict verifier floor rule
- proposed_price_cents must be >= strict_break_even_cents + min_buffer_cents
- If not, apply must set qty to 0 and set status THIN_BUFFER_SELL_STOP, and must block deploy if any SKU would be enabled with negative buffer.

Stale snapshot rules
- If snapshot_age_minutes > 120, then qty 0 for SKUs that are thin buffer at last known state.
- If snapshot_age_minutes > 360, then qty 0 globally.
- This is SELL STOP only, never “keep selling on old price.”

Category fee mapping rules
- All SKUs eligible for update must have category_key that maps to fee schedule.
- If missing, fail closed and block apply touching it.

Shipping estimator rules
- outbound_ship_cents = base_zone8_rate_cents + packaging_cents + ship_surcharge_buffer_cents
- ship_surcharge_buffer_cents is explicit, configurable per carrier, and oversize risk adds oversize_surcharge_buffer_cents.
- If dims imply oversize band and no model exists, qty 0 and status UNPRICEABLE_OVERSIZE_NO_MODEL.

Refresh policy rules
- Exactly hourly_budget_variants per hour are scraped.
- Selection policy is risk scored.
- Logs must include catalog_size, chosen_count, estimated_rotation_hours = ceil(catalog_size / chosen_count).

Do nots, because these cause deterministic loss
- Do not omit intl fee in strict mode, even if shipping is US only.
- Do not freeze price when stale, freezing still sells.
- Do not use a single fvf_pct_default for financial decisions.
- Do not treat return reserves as cost only.
- Do not allow calc A and calc B agreement to bypass strict verifier.

Implementation shape, separation of concerns
- Solver computes candidate proposals, but the strict verifier and apply gate decide if selling is allowed.
- Strict verifier does not share solver code paths. It may share only primitive math helpers like ceil_pct_cents.
- Apply gate is the only place allowed to set qty to 0 and write sell stop statuses.
