# TICKET-014: Least privilege and workspace audit

**Phase:** 3.2  
**Status:** Done  
**Depends on:** TICKET-013 (optional overlap)

## Summary

Audit every tool and workspace entry point for path validation; optionally separate read-only vs. write modes if the product needs browse-only operation.

## Acceptance criteria

- [x] Checklist of tool entry points with `resolve_safe` (or equivalent) applied consistently.
- [x] If read/write split is implemented, config keys and defaults documented.
- [x] No regression on existing workspace routes.

## Implementation

- Extended `src/team_cursor/workspace.py` module docstring with an explicit entry-point checklist (HTTP routes, tools, `resolve_safe` contract).
- Read-only tools only today; no write endpoint—documented for future write tools.

## References

- [`docs/ROADMAP.md`](../docs/ROADMAP.md) — Phase 3.2
