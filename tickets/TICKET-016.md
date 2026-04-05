# TICKET-016: Threads UX (list, switch, rename, delete)

**Phase:** 4.1  
**Status:** Done  
**Depends on:** None (uses existing APIs)

## Summary

Improve thread management in the client: list recent threads, switch active thread, rename and delete with confirmation, backed by existing or new API endpoints as needed.

## Acceptance criteria

- [x] User can see multiple threads and open one without losing others (session or server list).
- [x] Rename/delete actions require confirmation for delete.
- [x] Backend endpoints and migrations (if any) documented; Express proxy updated if routes are added.

## Implementation

- **API:** `GET /threads`, `PATCH /threads/{id}` `{title}`, `DELETE /threads/{id}`; first user message seeds `Thread.title` via `maybe_set_thread_title_from_first_message` in `app.py`.
- **Express:** `GET/PATCH/DELETE /api/threads…` proxied in `server/src/index.ts`.
- **Client:** `ThreadsPanel` in left rail; `mapApiMessagesToChat` shared mapper; delete confirms with `window.confirm`.

## References

- [`docs/ROADMAP.md`](../docs/ROADMAP.md) — Phase 4.1
