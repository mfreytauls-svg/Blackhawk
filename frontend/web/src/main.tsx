/*
main.tsx, app bootstrap
Generated: 2026-02-02T03:49:01.248739Z

Role
Bootstraps React app, wires providers, error boundaries, and global fetch client settings.

Inputs and outputs
- Inputs: DOM root.
- Outputs: mounted app.

Hard constraints
- No direct business logic, UI only.

Do
- Install a global error boundary.
- Configure HTTP client defaults, retries for 429 with backoff.
- Ensure UTC display rules are consistent.

Do not
- Do not open modals without validated payload.
- Do not ignore non 200 responses.

Estimated implementation size
- Target: ~220 lines (excluding tests, comments)

Notes
- Avoid ad hoc UI-first modals, all modals must be data driven and only open with validated payloads.
- All timestamps are UTC when crossing boundaries.
*/
