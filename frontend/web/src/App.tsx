/*
App.tsx, primary routes and screens
Generated: 2026-02-02T03:49:01.248739Z

Role
Defines top level UI screens, apply batch list, batch details, decision details, and status views.

Inputs and outputs
- Inputs: API payloads.
- Outputs: React UI.

Hard constraints
- Modals must be data driven and validated before open.

Do
- Render decision audit data from backend.
- Show strict_break_even, proposed price, buffer, and status codes.
- Provide safe controls that call backend endpoints, backend remains authority.

Do not
- Do not compute money logic in UI.
- Do not provide a bypass to set qty > 0 without backend validation.

Estimated implementation size
- Target: ~420 lines (excluding tests, comments)

Notes
- Avoid ad hoc UI-first modals, all modals must be data driven and only open with validated payloads.
- All timestamps are UTC when crossing boundaries.
*/
