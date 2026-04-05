# TICKET-011: Delegation SSE and UI signals

**Phase:** 2.3  
**Status:** Done  
**Depends on:** TICKET-010

## Summary

Emit SSE events for delegation start, progress (optional), and end so the client can show sub-runs in the tool strip or a dedicated panel.

## Acceptance criteria

- [x] New or extended event types are documented in code (TypeScript `StreamPayload` and Python `_sse` payloads stay aligned).
- [x] Express proxy forwards events unchanged if applicable.
- [x] Client renders delegation boundaries without breaking existing chat (graceful ignore if UI minimal in this ticket).

## Implementation

- Python: `delegation_start` (`delegation_id`, `thread_id`, `depth`, `mode`), `delegation_end` (`delegation_id`, `thread_id`, `status`, `detail`).
- `client/src/lib/sse.ts` — matching types.
- `App.tsx` — append `delegation_start` / `delegation_end` to Activity timeline.
- `MessageList.tsx` — render delegation lines.

## References

- [`docs/ROADMAP.md`](../docs/ROADMAP.md) — Phase 2.3
