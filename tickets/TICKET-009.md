# TICKET-009: Delegation contract and depth limits

**Phase:** 2.1  
**Status:** Done  
**Depends on:** TICKET-006 (conceptual; orchestration should exist)

## Summary

Define the `delegate_to_agent` (or equivalent) contract: inputs, correlation to parent `thread_id`, and enforcement of `orchestration.delegation_max_depth`.

## Acceptance criteria

- [x] Written contract in code (typed model) or `docs/` — payload fields, success/failure shapes.
- [x] Depth is checked before starting a child run; behavior when exceeded is defined (HTTP error vs. inline message).
- [x] Parent and child runs are correlatable for logging and SSE (IDs chosen and documented).

## Implementation

- `src/team_cursor/delegation_contract.py` — Pydantic `DelegateToAgentInput` (`goal`, optional `use_cursor_cloud`, `repository`, `ref`).
- `src/team_cursor/tools/context.py` — `ToolContext` with `delegation_depth`; `child_delegate()` for future nested runs.
- Depth rule: `run_delegate_to_agent` returns `error: delegation depth limit reached...` when `delegation_depth >= delegation_max_depth` (no exception; tool_result text).

## References

- [`docs/ROADMAP.md`](../docs/ROADMAP.md) — Phase 2.1
