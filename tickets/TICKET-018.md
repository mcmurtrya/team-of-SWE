# TICKET-018: Accessibility and responsive layout

**Phase:** 4.3  
**Status:** Done  
**Depends on:** None

## Summary

Keyboard and focus behavior, screen reader labels where needed, and responsive tweaks for narrow viewports.

## Acceptance criteria

- [x] Composer and primary actions reachable via keyboard; visible focus states.
- [x] Stop/cancel is accessible during streaming.
- [x] Three-column layout degrades predictably at the existing breakpoint (verify and fix gaps).

## Implementation

- Skip link to `#chat-main`, `main` with `aria-label="Chat conversation"`, `:focus-visible` already global.
- Composer Send/Stop `aria-label`; streaming cursor has `aria-label` on pulse.
- Mobile: `.rail-left` / `.chat-main` / `.rail-right` `order` and `min-height` tweaks.

## References

- [`docs/ROADMAP.md`](../docs/ROADMAP.md) — Phase 4.3
