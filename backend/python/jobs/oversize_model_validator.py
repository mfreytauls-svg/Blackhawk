"""
oversize_model_validator.py, oversize pricing model completeness job
Generated: 2026-02-02T03:49:01.248739Z

Role
Ensures oversize risk bands have explicit shipping buffer models. Fails closed when dims imply oversize and no model configured.

Inputs and outputs
- Inputs: dims data, shipping config.
- Outputs: status updates and report.

Hard constraints
- No SELECT *.
- UTC timestamps.

Do
- Identify SKUs with dims implying oversize band.
- Verify shipping model for that band exists in config.
- Sell stop those SKUs if model missing, set status UNPRICEABLE_OVERSIZE_NO_MODEL.
- Emit alerts and a summary report.

Do not
- Do not allow oversize SKUs to be enabled without explicit model.
- Do not apply optimistic shipping buffers for oversize.

Estimated implementation size
- Target: ~380 lines (excluding tests, comments)

Notes
- All timestamps are UTC.
- All DB queries must be parameterized.
- No SELECT * anywhere.
- Prefer created_at_utc, fallback posted_at_utc, never id for time ordering.
- Fail fast on schema drift, zero-row anomalies, or strict verifier failures.
"""
