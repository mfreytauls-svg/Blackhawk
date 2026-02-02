"""
status_codes.py, canonical status codes and meanings
Generated: 2026-02-02T03:49:01.248739Z

Role
Defines status codes used across pipeline, apply_decisions, logs, and UI. Single source of truth.

Inputs and outputs
- Inputs: none.
- Outputs: constants, mapping dicts.

Hard constraints
- No imports of DB or network modules.

Do
- Define status constants for all fail closed states.
- Include human readable message templates and machine stable code strings.
- Keep codes stable over time, changing meaning requires migration notes.

Do not
- Do not create ad hoc status strings in other modules.
- Do not reuse codes for different meanings.

Estimated implementation size
- Target: ~220 lines (excluding tests, comments)

Notes
- All timestamps are UTC.
- All DB queries must be parameterized.
- No SELECT * anywhere.
- Prefer created_at_utc, fallback posted_at_utc, never id for time ordering.
- Fail fast on schema drift, zero-row anomalies, or strict verifier failures.
"""
