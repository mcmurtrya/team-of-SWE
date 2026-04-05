# TICKET-013: Cursor tool gating via feature flags

**Phase:** 3.1  
**Status:** Done  
**Depends on:** TICKET-005 (tools exist to gate)

## Summary

Wire `features.enable_cursor_tool` (and split flags if needed) so Cursor API calls and high-risk tools are disabled unless explicitly enabled.

## Acceptance criteria

- [x] All Cursor Cloud and dangerous tool code paths check the flag(s).
- [x] Disabled behavior returns a clear API error or SSE error event consistent with existing patterns.
- [x] Default in `config/app.yaml` remains safe (off) unless product decides otherwise.

## Implementation

- `GET`/`POST` `/cursor/agents` call `_require_cursor_feature_enabled()` before the Cursor API key check; **403** when disabled.
- `GET /features` (authenticated) returns `{ "enable_cursor_tool": bool }` for UI.
- `delegate_to_agent` + Cursor path was already gated in `delegation.py`; HTTP routes now match.

## References

- [`docs/ROADMAP.md`](../docs/ROADMAP.md) — Phase 3.1
