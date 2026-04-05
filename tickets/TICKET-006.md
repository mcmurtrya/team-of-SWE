# TICKET-006: Anthropic tool-use loop in `/chat`

**Phase:** 1.2  
**Status:** Done  
**Depends on:** TICKET-005

## Summary

Implement the multi-step loop: model may request tools, server executes them, results are fed back until the model finishes or limits are hit. Map lifecycle to existing SSE events where applicable.

## Acceptance criteria

- [x] When tools are registered, `/chat` uses the Messages API with tools enabled (or equivalent supported API surface).
- [x] Tool invocations emit `tool_start` / `tool_end` (and `file_written` when a file changes).
- [x] Hard stop at `max_rounds` / `max_tool_calls` with a clear user-visible error or summary event.
- [x] No Anthropic key still uses stub path without breaking tests.

## Implementation

- `src/team_cursor/anthropic_loop.py` — `stream_anthropic_with_tools` uses `AsyncAnthropic.messages.create` in a loop with `get_settings().orchestration` limits.
- `file_written` is emitted by the stub stream only today; read-only workspace tools do not write files. A future write tool can emit `file_written` from `execute_tool` or the loop.

## References

- [`docs/ROADMAP.md`](../docs/ROADMAP.md) — Phase 1.2
