# Backend tests

Test philosophy: the safety invariants are the product. Tests must block deploy if any invariant is violated.

Must have:
- unit tests for cents math, rounding, intl fee strict inclusion, fee schedule fail closed, reserves dual basis
- unit tests for stale snapshot sell stop behavior
- unit test that apply gate blocks any enablement with negative buffer
- integration tests for schema_guard in CI and local runs
- integration test for apply idempotency, rerun does not double apply

Rules:
- Tests must fail fast and print diagnostics.
- No network calls in unit tests.
