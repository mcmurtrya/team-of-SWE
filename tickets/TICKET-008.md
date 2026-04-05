# TICKET-008: Tool loop automated tests

**Phase:** 1.4  
**Status:** Done  
**Depends on:** TICKET-006

## Summary

Add unit or integration tests that mock Anthropic responses including tool-use sequences, without calling the network.

## Acceptance criteria

- [x] At least one test: model returns `tool_use` → server executes → follow-up assistant text.
- [x] At least one test: path with no tools still passes (regression for stub/simple path).
- [x] Tests run in default `uv run pytest` with no external keys.

## Implementation

- `tests/test_agent_loop.py` — mocks `AsyncAnthropic` with `SimpleNamespace` blocks; covers tool round + text round and text-only round.
- Stub/chat regression remains in `tests/test_chat_integration.py`.

## References

- [`docs/ROADMAP.md`](../docs/ROADMAP.md) — Phase 1.4
