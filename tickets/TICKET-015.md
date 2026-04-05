# TICKET-015: Security and feature documentation

**Phase:** 3.3  
**Status:** Done  
**Depends on:** TICKET-013

## Summary

Document environment variables, feature flags, and security assumptions (keys server-only, workspace sandbox) for operators and contributors.

## Acceptance criteria

- [x] `.env.example` lists `TEAM_CURSOR_FEATURES__ENABLE_CURSOR_TOOL` and related vars.
- [x] Short `docs/security.md` or a dedicated section in `docs/ROADMAP.md` — no secrets, clear threat model at a basic level.
- [x] Link from root `README.md` if one exists and is maintained. (Added minimal [`README.md`](../README.md).)

## Implementation

- [`docs/security.md`](../docs/security.md) — auth, secrets, Cursor gating, workspace.
- [`.env.example`](../.env.example) — clarified Cursor feature flag line.
- [`docs/ROADMAP.md`](../docs/ROADMAP.md) Phase 3.3 links to `security.md`.

## References

- [`docs/ROADMAP.md`](../docs/ROADMAP.md) — Phase 3.3
