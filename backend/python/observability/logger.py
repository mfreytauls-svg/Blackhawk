"""
logger.py, structured logging helpers
Generated: 2026-02-02T03:49:01.248739Z

Role
Defines structured logging format and helpers, stable event codes, and redaction utilities.

Inputs and outputs
- Inputs: message, context dict.
- Outputs: log lines.

Hard constraints
- No hard dependency on external log collectors.

Do
- Provide logger that can emit JSON logs when configured.
- Expose log_event(code, message, context) with stable codes.
- Redact secrets, tokens, and any sensitive identifiers.
- Use UTC timestamps in log payloads.

Do not
- Do not swallow exceptions.
- Do not log raw headers or tokens.

Estimated implementation size
- Target: ~260 lines (excluding tests, comments)

Notes
- All timestamps are UTC.
- All DB queries must be parameterized.
- No SELECT * anywhere.
- Prefer created_at_utc, fallback posted_at_utc, never id for time ordering.
- Fail fast on schema drift, zero-row anomalies, or strict verifier failures.
"""
