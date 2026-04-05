# TICKET-012: Delegation tests

**Phase:** 2.4  
**Status:** Done  
**Depends on:** TICKET-010

## Summary

Automated tests for depth limits, mock delegate returning fixed output, and persistence of delegation boundaries in the transcript.

## Acceptance criteria

- [x] Depth exceeded case covered.
- [x] Happy path with mocked delegate.
- [x] Parent transcript records delegation metadata as designed in TICKET-007/009.

## Implementation

- `tests/test_delegation.py` — depth limit (`TEAM_CURSOR_ORCHESTRATION__DELEGATION_MAX_DEPTH=0`), in-process success (AsyncMock), Cursor path disabled without feature flag, full stream mock with `delegate_to_agent` + persisted `extra.delegation_id`.

## References

- [`docs/ROADMAP.md`](../docs/ROADMAP.md) — Phase 2.4
