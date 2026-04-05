# TICKET-010: Delegation backend implementation

**Phase:** 2.2  
**Status:** Done  
**Depends on:** TICKET-009

## Summary

Implement the server-side delegation path: spawn child agent work (in-process or Cursor Cloud per product choice), collect a bounded summary, and merge back into the parent conversation flow.

## Acceptance criteria

- [x] Delegation entry point is reachable from the tool loop or an explicit tool.
- [x] Secrets (Cursor API key, repo URLs) stay server-side only.
- [x] Child failure does not crash the parent process; errors surface to the user in a controlled way.

## Implementation

- New Anthropic tool `delegate_to_agent` in `tools/registry.py`.
- `src/team_cursor/delegation.py` — `run_delegate_to_agent`: default **in-process** sub-call via `AsyncAnthropic.messages.create` (no tools on sub-run). Optional **Cursor Cloud** path when `use_cursor_cloud` + `features.enable_cursor_tool` + repo + `CURSOR_API_KEY`.
- Wired from `anthropic_loop.py` for `delegate_to_agent` tool_use blocks.

## References

- [`docs/ROADMAP.md`](../docs/ROADMAP.md) — Phase 2.2
