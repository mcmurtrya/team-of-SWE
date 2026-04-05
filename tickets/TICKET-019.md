# TICKET-019: Empty and edge states

**Phase:** 4.4  
**Status:** Done  
**Depends on:** None

## Summary

Polish first-run and failure experiences: empty thread, missing API key, network errors, and long-running delegation messaging.

## Acceptance criteria

- [x] Empty state explains what to do (e.g. type a message) without looking broken.
- [x] Missing `VITE_API_KEY` / auth errors use consistent copy and recovery hints.
- [x] Generic network failures do not leave the UI stuck in “streaming” forever.

## Implementation

- Empty state copy in `MessageList` (`empty-state`); optional hint when API key missing from `App`.
- Header banner when `!getApiKey`; inline error bubble copy updated for missing key.
- Network errors: catch branch detects fetch/network patterns and suggests API/Vite proxy; `finally` still clears `streaming` status.

## References

- [`docs/ROADMAP.md`](../docs/ROADMAP.md) — Phase 4.4
