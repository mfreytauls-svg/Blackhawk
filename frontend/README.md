# Frontend

Frontend is optional but supported. It exists to view decisions, statuses, and run controls.

Rules:
- UI must never bypass backend safety gates.
- Any modal must be data driven and only open when payload is validated.
- Handle 401, 403, 404, 409, 422, 429 with backoff, 500 with retry strategy, show clear state.
