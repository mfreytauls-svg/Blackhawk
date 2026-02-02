/*
vite.config.ts, Vite config
Generated: 2026-02-02T03:49:01.248739Z

Role
Defines Vite build and dev server config for LMCC web UI.

Inputs and outputs
- Inputs: environment variables, build args.
- Outputs: Vite config object.

Hard constraints
- Must compile under strict TS.
- No runtime side effects beyond config export.

Do
- Configure API proxy safely if needed.
- Keep build outputs deterministic.

Do not
- Do not hardcode secrets.
- Do not disable CSP related protections in production builds.

Estimated implementation size
- Target: ~160 lines (excluding tests, comments)

Notes
- Avoid ad hoc UI-first modals, all modals must be data driven and only open with validated payloads.
- All timestamps are UTC when crossing boundaries.
*/
