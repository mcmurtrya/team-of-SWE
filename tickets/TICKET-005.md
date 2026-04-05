# TICKET-005: Tool registry

**Phase:** 1.1  
**Status:** Done  
**Depends on:** TICKET-001 (recommended baseline)

## Summary

Introduce a single registry mapping tool names to implementations and metadata (description/schema), aligned with `orchestration.max_rounds` and `orchestration.max_tool_calls` from settings.

## Acceptance criteria

- [x] Registry module or package location is documented (e.g. `src/team_cursor/tools/`).
- [x] Each tool has a stable string name and enough metadata for Anthropic tool definitions.
- [x] Limits from config are read in one place and passed into the future tool loop (stub acceptable until TICKET-006).

## Implementation

- `src/team_cursor/tools/registry.py` — `anthropic_tool_definitions()` for `read_workspace_file` and `list_workspace_tree`.
- `src/team_cursor/tools/execute.py` — `execute_tool(ctx, name, input)` with `ToolContext`.

## References

- [`docs/ROADMAP.md`](../docs/ROADMAP.md) — Phase 1.1
