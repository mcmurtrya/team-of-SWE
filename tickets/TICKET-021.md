# TICKET-021: Local dev ergonomics

**Phase:** 5.2  
**Status:** Done  
**Depends on:** None

## Summary

One-command or clearly documented recipe to run API, Vite, and optional DB reset for local development.

## Acceptance criteria

- [x] Documented in root `README.md` or `docs/DEV.md`: exact commands, ports, env files.
- [x] Optional: `justfile`, `Makefile`, or `package.json` script using `concurrently` — match repo conventions.
- [x] New contributor can follow steps in under ~10 minutes given Node + uv installed.

## References

- [`docs/ROADMAP.md`](../docs/ROADMAP.md) — Phase 5.2
