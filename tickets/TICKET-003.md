# TICKET-003: Manual QA smoke checklist

**Phase:** 0.2  
**Status:** Done  
**Depends on:** None

## Summary

Capture a short, repeatable manual smoke checklist so releases do not rely on memory. Prefer living in repo docs so it stays versioned.

## Acceptance criteria

- [x] Checklist covers: start API + Vite (or documented proxy), send chat, verify `meta` / thread persistence, reload page and confirm message hydration, **New chat** clears thread and starts fresh.
- [x] Optional line for workspace file panel refresh after a write (when tools exist).
- [x] Document lives under `docs/` (e.g. `docs/SMOKE.md`) or a section in `docs/ROADMAP.md` — single source linked from `tickets/README.md` or main README if present.

## References

- [`docs/ROADMAP.md`](../docs/ROADMAP.md) — Phase 0.2
