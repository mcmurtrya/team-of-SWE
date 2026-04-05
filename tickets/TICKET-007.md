# TICKET-007: Persist tool calls and results

**Phase:** 1.3  
**Status:** Done  
**Depends on:** TICKET-006

## Summary

Extend persistence so threads can be replayed or audited: store tool calls and outcomes, not only user/assistant text.

## Acceptance criteria

- [x] Schema change (new columns or tables) with migration strategy documented for SQLite (recreate or lightweight migration).
- [x] `GET /threads/{id}/messages` returns enough structure for the UI to render history, or a documented subset with assistant text summaries.
- [x] Existing messages without tool rows remain valid.

## Implementation

- Reused existing `messages` columns: `tool_name`, `tool_call_id`, `extra_json` for tool-use metadata; `role` = `tool` for tool results; assistant text remains `role` = `assistant`.
- `list_messages` now includes an `extra` field (JSON string or null) for tool-use inputs.
- No new migration file: existing SQLite DBs already have these columns from the initial model.

## References

- [`docs/ROADMAP.md`](../docs/ROADMAP.md) — Phase 1.3
