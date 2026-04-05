# TICKET-020: CI pipeline

**Phase:** 5.1  
**Status:** Done  
**Depends on:** None

## Summary

Add continuous integration (e.g. GitHub Actions) running Python tests and client build on each push/PR.

## Acceptance criteria

- [x] Workflow installs dependencies via `uv` and runs `uv run pytest`.
- [x] Client: `npm ci` and `npm run build` in `client/`.
- [x] Optional: `tsc --noEmit` for `server/` if TypeScript is part of the release bar.
- [x] Document required secrets (if any — ideally none for unit tests).

## References

- [`docs/ROADMAP.md`](../docs/ROADMAP.md) — Phase 5.1
