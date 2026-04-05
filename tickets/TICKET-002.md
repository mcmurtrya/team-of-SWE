# TICKET-002: Thread API error coverage (404 unknown thread)

**Phase:** 0.1  
**Status:** Done  
**Depends on:** None

## Summary

Add tests proving correct HTTP status and body when clients reference a thread that does not exist.

## Acceptance criteria

- [x] `POST /chat` with a random `thread_id` that was never created returns **404** with a clear `detail` (or documented error shape).
- [x] `GET /threads/{thread_id}/messages` for a non-existent thread returns **404**.
- [x] Tests live alongside other API tests; documented in ticket **001** module or a dedicated `test_threads_api.py` if cleaner.

## Implementation notes

- `POST /chat` validates `thread_id` **before** returning `StreamingResponse`, so 404 is not emitted mid-SSE (see `src/team_cursor/app.py`).

## References

- [`docs/ROADMAP.md`](../docs/ROADMAP.md) — Phase 0.1
