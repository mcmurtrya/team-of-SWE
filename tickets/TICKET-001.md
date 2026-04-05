# TICKET-001: Chat integration tests (stub stream, SSE, DB)

**Phase:** 0.1  
**Status:** Done  
**Depends on:** None

## Summary

Add automated integration coverage for `POST /chat` when the Anthropic client is not configured (stub stream path): verify SSE event order, `meta.thread_id`, and persisted user and assistant messages in SQLite.

## Acceptance criteria

- [x] New test module (e.g. `tests/test_chat_integration.py`) uses `TestClient` with app lifespan and a temporary or in-memory database via `DATABASE_URL` / session factory override pattern consistent with existing tests.
- [x] With `ANTHROPIC_API_KEY` unset, first SSE payload is `type: meta` with a UUID `thread_id`.
- [x] Stream includes token(s) and terminates with `done` (or equivalent end signaling used today).
- [x] After the response completes, DB contains the user message and assistant message for that `thread_id`.
- [x] `uv run pytest` passes in CI-relevant configuration.

## References

- [`docs/ROADMAP.md`](../docs/ROADMAP.md) — Phase 0.1
