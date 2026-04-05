# Architecture roadmap

This document **expands [§9 of the architecture analysis](#current-boundaries-gaps-and-risks)** (intentional boundaries, gaps, and risks) into a **prioritized roadmap**. It complements [`ROADMAP.md`](ROADMAP.md) (product tickets) and [`REFACTOR_PLAN.md`](REFACTOR_PLAN.md) (refactor and ops hygiene).

---

## Current boundaries, gaps, and risks

### B1 — Two “agent surfaces” without a single integration story

- **`pm_agents`**: synchronous, structured reports (Anthropic only), driven by a **project profile** dict. Not invoked from **`POST /chat`** or from tools today.
- **Main chat loop** (`anthropic_loop`): streaming, tools, DB persistence, SSE — **no** automatic use of `pm_agents`.
- **Risk**: duplicated mental models (“which path do I use?”) and duplicated prompt maintenance unless **`role_prompts`** stays the single source (already partially true for Cursor role tools).

### B2 — Durable history vs model context

- **SQLite** stores full **threads** and **messages** for hydration and audit.
- **Phase A (implemented):** prior turns are loaded within a **character budget** and passed into Anthropic **`messages`** via **`chat_history.py`** / **`anthropic_loop`**. Tuning the budget and summarization policy remains a product/ops concern.
- **Residual risk:** very long threads may still hit model limits or need summarization beyond truncation.

### B3 — API contract between Express and FastAPI

- **FastAPI ↔ client:** **Phase B** — OpenAPI export, generated **`client/src/api/openapi-schema.ts`**, CI contract check.
- **Express** still **proxies** by hand (no generated route typings in **`server/`** yet).
- **Risk:** Express-only path drift is lower than before for **Python payloads**, but proxy code must still match new routes and headers.

### B4 — SSE as implicit contract

- **Phase D:** **`protocol_version`** on **`meta`**, documented in [`docs/SSE.md`](SSE.md) (including **`error.request_id`** for correlation).
- **Risk:** new event types still require coordinated Python, proxy, and **`client/src/lib/sse.ts`** updates.

### B5 — Client test gap

- **Python:** broad pytest coverage.
- **Phase E (partial):** Playwright **smoke** in CI (shell, theme/density controls). **Full** chat → SSE **`done`** (or assistant text) in CI is **not** implemented (would need API key handling or a mock).

### B6 — Observability across tiers

- **Phase F (implemented for correlation):** **`X-Request-Id`**, Express forward + log line, FastAPI **`chat_stream_start`**, SSE **`error.request_id`**, client display of **Request ID** on failures.
- **Optional:** structured JSON logging on FastAPI (see Phase F work item 2) for log aggregation.

---

## Roadmap overview

| Phase | Theme | Primary outcome |
|------|--------|-----------------|
| **A** | **Model context** | Orchestrator sees recent thread history within token budget. |
| **B** | **Contract clarity** | Fewer drift bugs between FastAPI, Express, and client. |
| **C** | **`pm_agents` integration** | One documented way to run specialist reports from the product surface (optional tools or HTTP). |
| **D** | **Streaming protocol** | Versioned or documented SSE contract; safer evolution. |
| **E** | **Client confidence** | Smoke E2E for critical UI paths. |
| **F** | **Cross-tier tracing** | Request/correlation id for logs (ties to REFACTOR_PLAN Phase 4). |

Phases **A–B** reduce user-visible bugs and architectural debt; **C** is product-facing; **D–F** scale maintainability.

---

## Step-by-step plan

Use this as the **ordered checklist** for what was executed, how to **maintain** it, and what to do **next**. Detailed phase notes follow in the sections below.

### Part 1 — Shipped milestones (do not redo; preserve)

| Step | Action | Where to verify |
|------|--------|-----------------|
| **1** | **Conversation context in the model** — budgeted prior-thread history in Anthropic **`messages`**. | `chat_history.py`, `anthropic_loop.py`, `orchestration.chat_history_max_chars`, tests in `tests/test_chat_history.py`, `tests/test_agent_loop.py`. |
| **2** | **API contract parity (FastAPI → client)** — export OpenAPI, generate TS types, CI drift gate. | `scripts/export_openapi.py`, `contracts/openapi.json`, `npm run verify:api-contract`, `tests/test_openapi_contract.py`. |
| **3** | **SSE protocol version + documentation** — `protocol_version` on `meta`, event table, bump process. | `sse_protocol.py`, `docs/SSE.md`, `docs/RELEASE.md`. |
| **4** | **Cross-tier correlation** — `X-Request-Id`, Express forward, FastAPI logs, `error.request_id`, UI line on failures. | `App.tsx`, `server/src/index.ts`, `app.py`, `sse_protocol.error_event`, `docs/SSE.md`. |
| **5** | **Client E2E smoke** — Playwright against production build; shell + theme + density. | `e2e/smoke.spec.ts`, `npm run test:e2e`, `.github/workflows/ci.yml`. |
| **6** | **`pm_agents` via HTTP** — specialist reports route + Express proxy + tests (no duplicate prompts). | `POST /reports/pm-profile`, `tests/test_pm_reports_api.py`, `docs/security.md`. |

### Part 2 — Ongoing maintenance (every change)

| Step | When | Action |
|------|------|--------|
| **M1** | After changing FastAPI routes or Pydantic models | Run **`npm run generate:api-types`**, commit **`contracts/openapi.json`** + **`openapi-schema.ts`**, ensure **`npm run verify:api-contract`** passes. |
| **M2** | After adding or renaming SSE events | Update **`docs/SSE.md`**, **`client/src/lib/sse.ts`**, and consider bumping **`SSE_PROTOCOL_VERSION`** per **`docs/RELEASE.md`**. |
| **M3** | Before merge | Run **`npm run ci`** (pytest + contract + builds + Playwright). |

### Part 3 — Recommended next work (prioritize in order)

| Step | Item | Rationale |
|------|------|-----------|
| **N1** | **Structured FastAPI logging** (thread_id, request_id, route, level) — Phase F remainder | Easier operations and log aggregation without scraping plain text. |
| **N2** | **Deeper E2E** — one test that completes a chat turn (mock backend, stub API key in CI, or dedicated test env) | Catches regressions in SSE parsing, streaming UI, and thread persistence. |
| **N3** | **`pm_agents` as chat tools** (optional product) | Single integration story for B1; reuse `_run_pm_agent` / prompts, no second copy of role text. |
| **N4** | **Express typings** from same OpenAPI (or shared `packages/api-types`) | Reduces proxy drift; optional once API surface stabilizes. |
| **N5** | **Client UI for PM reports** (if product wants it) | Wire **`POST /api/reports/pm-profile`** to a panel or flow beyond raw HTTP. |

### Part 4 — Product sequencing reminder

If you are planning releases: **stabilize context + contract (done)** → **SSE + tracing (done)** → **E2E depth (N2)** when chat quality matters for CI → **PM tools/UI (N3/N5)** when reports are first-class → **ops logging (N1)** when you run outside local dev.

---

## Phase A — Conversation context in the LLM

**Status:** **Implemented** (see `chat_history.py`, `orchestration.chat_history_max_chars`, `anthropic_loop`).

**Goal:** Align **mental model** (“thread”) with **model input** without blowing token limits.

**Work items**

1. **Define policy**: max messages, max characters, whether to include **tool** rows as summaries or omit them, and how to truncate.
2. **Implement in `anthropic_loop`** (or a thin `history.py` helper): load prior messages via **`db_repo.list_messages`** for `thread_id`, format as Anthropic `messages` (respecting tool_use/tool_result pairing rules for any future multi-turn tool history).
3. **Tests**: thread with two user turns — second turn should see first assistant reply in the constructed history (mock Anthropic and assert `messages` payload).
4. **Docs**: note token implications in **`docs/DEV.md`** or architecture notes.

**Exit criteria:** Integration test proves history is passed; documented limits; no regression on single-turn flows.

**Depends on:** None (foundational).

---

## Phase B — API contract parity

**Status:** **Implemented** — FastAPI is the **source of truth**; Express remains a **proxy** (no duplicate route typings in TypeScript yet).

**Goal:** Make **FastAPI ↔ client** changes safer; Express follows the same JSON by forwarding.

**What shipped**

1. **`contracts/openapi.json`** — exported via **`scripts/export_openapi.py`** (`uv run python scripts/export_openapi.py`).
2. **Typed response models** in **`app.py`** (`ThreadsListResponse`, `ThreadMessagesResponse`, `WorkspaceTreeResponse`, …) so OpenAPI lists concrete schemas instead of opaque `object`.
3. **`client/src/api/openapi-schema.ts`** — generated with **`openapi-typescript`** (`npm run generate:api-types` from repo root, or `-w client`).
4. **`client/src/api/api-types.ts`** — named aliases (`ThreadSummary`, …) for imports.
5. **CI / `npm run ci`** — **`npm run verify:api-contract`** fails if `contracts/openapi.json` or **`openapi-schema.ts`** drift from the current app (run **`npm run generate:api-types`** after API changes).
6. **Tests** — **`tests/test_openapi_contract.py`** (paths + schema names + committed file matches app).

**Express note:** Browser calls **`/api/chat`**, **`/api/threads`**, … — Express strips the **`/api`** prefix when proxying to Python. OpenAPI paths are **`/chat`**, **`/threads`**, … (Python routes). Types describe the **Python** payloads; add the `/api` prefix only in the URL builder.

**Optional later:** generate types for **`server/`** from the same OpenAPI, or a thin **`packages/api-types`** workspace.

**Exit criteria:** New field added on Python side fails CI if client types are not updated (or generation is automatic).

**Depends on:** None; can run parallel to Phase A.

---

## Phase C — `pm_agents` integration

**Status:** **Implemented (HTTP)** — **`POST /reports/pm-profile`** with **`role`** + **`profile`** JSON; Express proxy **`POST /api/reports/pm-profile`**. Same prompts as **`team_cursor.pm_agents`** (no duplicate bodies). Optional future work: register **tools** on the main chat agent that call the same `_run_pm_agent` helper.

**Goal:** **One clear story** for structured PM-style outputs alongside chat.

**Options (choose one primary; others can wait)**

1. **HTTP**: `POST /reports/pm-profile` with profile JSON → returns text (auth same as API). UI button “Generate report” separate from chat stream.
2. **Tools**: Register **`pm_report_data_engineer`**-style tools that call `pm_agents` internally (no Cursor), so the **main** model can request a report without leaving chat.
3. **CLI only**: Document `uv run python -m team_cursor...` for operators; no UI.

**Work items**

- Wire chosen path to **`role_prompts`** / **`pm_agents`** only (no duplicate prompt bodies).
- **`CHANGELOG`** / **`docs/security.md`**: auth and rate limits for new routes.

**Exit criteria:** Documented entry point; tests for the chosen path; no second copy of role text.

**Depends on:** None logically; product can prioritize vs Phase A.

---

## Phase D — SSE event contract

**Status:** **Implemented** — **`protocol_version`** on **`meta`** (`sse_protocol.py`), full table in [`docs/SSE.md`](SSE.md), bump notes in [`docs/RELEASE.md`](RELEASE.md).

**Goal:** Safer evolution of streaming behavior.

**Work items**

1. Add optional **`protocol_version`** (integer) on first **`meta`** event or a dedicated **`hello`** event once per stream.
2. Document all event types in **`docs/`** (table: type, fields, producer, consumer files).
3. Client: ignore unknown event types gracefully (already partly true via `Record<string, unknown>`).

**Exit criteria:** Doc is source of truth; version bump procedure in **`RELEASE.md`**.

**Depends on:** None; small effort anytime.

---

## Phase E — Client E2E smoke

**Status:** **Implemented (smoke)** — **`@playwright/test`** at repo root, **`e2e/smoke.spec.ts`** (production build + **`vite preview`**), **`npm run test:e2e`** and **`npm run ci`**; GitHub Actions installs Chromium and runs E2E after builds.

**Goal:** Catch proxy + SSE + thread regressions before release.

**Work items**

1. ~~Add Playwright (or Cypress) in **`client/`** or repo root.~~
2. **Stub** or **local stack**: minimal test that loads UI, sets API key (or mock), creates/sends message, sees **done** or assistant content — **optional follow-up** (current smoke asserts heading + **New chat** only so it stays stable when **`VITE_API_KEY`** is baked into the bundle).
3. ~~Optional: run in CI on `ubuntu`~~ — **done** (`npx playwright install --with-deps chromium`).

**Exit criteria:** One green E2E in CI or documented manual nightly; listed in **`docs/DEV.md`**.

**Depends on:** Stable **`/health`** (already present via proxy).

---

## Phase F — Correlation and logging

**Status:** **Implemented** — chat **`POST`** sends **`X-Request-Id`** from the client (`App.tsx`), Express forwards to Python and logs **`[server] proxy POST /chat X-Request-Id=…`** when present; CORS allows **`X-Request-Id`**. FastAPI **`/chat`** logs **`chat_stream_start`** with `thread_id` and `request_id`. SSE **`error`** events include optional **`request_id`** (`sse_protocol.error_event`); the client shows it on failed assistant turns and attaches the outbound id for HTTP/network errors.

**Goal:** Tie browser → Express → FastAPI for support and incident response.

**Work items**

1. ~~Client generates **`X-Request-Id`** (UUID) per chat POST; Express forwards; FastAPI logs and echoes in SSE **`error`** when applicable.~~
2. Structured logs on FastAPI (thread_id, request_id, route).

**Exit criteria:** Single request traceable across logs; privacy review (no secrets in logs).

**Depends on:** None; aligns with [`REFACTOR_PLAN.md`](REFACTOR_PLAN.md) Phase 4.

---

## Relation to other docs

- **Product backlog** → [`docs/ROADMAP.md`](ROADMAP.md), [`tickets/`](README.md).
- **Refactors, linters, bundle, CI** → [`docs/REFACTOR_PLAN.md`](REFACTOR_PLAN.md).
- **Keys and gating** → [`docs/security.md`](security.md).

---

## Architecture analysis reference

Section **9** of the in-repo analysis states:

- **`pm_agents`** is a parallel surface to chat (same role DNA via **`role_prompts`**, different entrypoint).
- **Full message history** is stored for the **UI**; **Phase A** injects a **budgeted** slice into **Anthropic `messages`**.
- **FastAPI** and the **React client** share generated types via OpenAPI (**Phase B**); **Express** remains a manual proxy.

This roadmap is the expansion and execution plan for those points.
