# Ticket index

Tickets track work from [`docs/ROADMAP.md`](../docs/ROADMAP.md). Status values: **Open**, **In progress**, **Done** (update as you go).

| ID | Title | Phase | Status |
|----|--------|-------|--------|
| [TICKET-001](./TICKET-001.md) | Chat integration tests (stub stream, SSE, DB) | 0 | Done |
| [TICKET-002](./TICKET-002.md) | Thread API error coverage (404 unknown thread) | 0 | Done |
| [TICKET-003](./TICKET-003.md) | Manual QA smoke checklist | 0 | Done |
| [TICKET-004](./TICKET-004.md) | Data hygiene and env documentation | 0 | Done |
| [TICKET-005](./TICKET-005.md) | Tool registry | 1 | Done |
| [TICKET-006](./TICKET-006.md) | Anthropic tool-use loop in `/chat` | 1 | Done |
| [TICKET-007](./TICKET-007.md) | Persist tool calls and results | 1 | Done |
| [TICKET-008](./TICKET-008.md) | Tool loop automated tests | 1 | Done |
| [TICKET-009](./TICKET-009.md) | Delegation contract and depth limits | 2 | Done |
| [TICKET-010](./TICKET-010.md) | Delegation backend implementation | 2 | Done |
| [TICKET-011](./TICKET-011.md) | Delegation SSE and UI signals | 2 | Done |
| [TICKET-012](./TICKET-012.md) | Delegation tests | 2 | Done |
| [TICKET-013](./TICKET-013.md) | Cursor tool gating via feature flags | 3 | Done |
| [TICKET-014](./TICKET-014.md) | Least privilege and workspace audit | 3 | Done |
| [TICKET-015](./TICKET-015.md) | Security and feature documentation | 3 | Done |
| [TICKET-016](./TICKET-016.md) | Threads UX (list, switch, rename, delete) | 4 | Done |
| [TICKET-017](./TICKET-017.md) | Agent activity timeline | 4 | Done |
| [TICKET-018](./TICKET-018.md) | Accessibility and responsive layout | 4 | Done |
| [TICKET-019](./TICKET-019.md) | Empty and edge states | 4 | Done |
| [TICKET-020](./TICKET-020.md) | CI pipeline | 5 | Done |
| [TICKET-021](./TICKET-021.md) | Local dev ergonomics | 5 | Done |
| [TICKET-022](./TICKET-022.md) | Release and versioning hygiene | 5 | Done |

### Dependency hints

- **001–004** can run in parallel; **002** is small and pairs with **001**.
- **005 → 006 → 007 → 008** (Phase 1 chain).
- **009** before **010–012**; **010** before **011**.
- **013** can start early; **014–015** align with **013**.
- **016–019** mostly independent; **017** benefits from **006/011**.
- **020** is independent; **021–022** after or alongside **020**.
