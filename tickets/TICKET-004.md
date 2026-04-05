# TICKET-004: Data hygiene and env documentation

**Phase:** 0.3  
**Status:** Done  
**Depends on:** None

## Summary

Ensure local SQLite data and optional local config are clearly documented and ignored from version control where appropriate.

## Acceptance criteria

- [x] `.gitignore` includes `data/` and `config/app.local.yaml` (verify; add if missing).
- [x] `.env.example` mentions resetting or backing up `data/*.db` if users need a clean slate.
- [x] No secrets committed; optional note on never committing `app.local.yaml` if it holds overrides.

## References

- [`docs/ROADMAP.md`](../docs/ROADMAP.md) — Phase 0.3
