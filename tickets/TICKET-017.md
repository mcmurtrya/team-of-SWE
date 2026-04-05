# TICKET-017: Agent activity timeline

**Phase:** 4.2  
**Status:** Done  
**Depends on:** TICKET-006, TICKET-011 (full value when tools and delegation exist)

## Summary

Present tool steps, delegation events, and streaming text as a coherent timeline (collapsible tool blocks, optional timestamps).

## Acceptance criteria

- [x] Tool strip or main area reflects `tool_start`, `tool_end`, `file_written`, and delegation events consistently.
- [x] Long runs remain scrollable and readable; no major layout break on mobile width.
- [x] Types in `client/src/types/chat.ts` stay aligned with SSE payloads.

## Implementation

- `client/src/lib/activityTimeline.ts` — `collapseToolSteps` groups delegation and tool runs.
- `CollapsedActivityItem` in `types/chat.ts`; `MessageList` renders `<details>` rows for tools and delegations.

## References

- [`docs/ROADMAP.md`](../docs/ROADMAP.md) — Phase 4.2
