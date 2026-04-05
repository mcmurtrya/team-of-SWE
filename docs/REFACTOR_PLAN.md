# Refactor, optimize, and improve — phased plan

Step-by-step plan for this codebase (FastAPI + SQLite + Anthropic loop, Express proxy, Vite React client, workspace tools, delegation, CI). Phases are ordered so each step **reduces risk** before deeper changes.

---

## Phase 1 — Baseline and guardrails (low risk, high leverage)

**Goal:** Know what “good” looks like before moving code.

1. **Lock the quality bar** — Keep **`npm run ci`** and **`uv run pytest`** green; treat them as the merge gate.
2. **Static analysis on Python** — Add **Ruff** (lint + format) and optionally **mypy** or **pyright** on `src/team_cursor/` with a small, strict baseline (expand gradually).
3. **Frontend lint/format** — Ensure **ESLint** + **Prettier** (or project-standard formatter) run in CI for `client/` (and optionally `server/`).
4. **Inventory hotspots** — List oversized modules (**`app.py`**, **`App.tsx`**, **`anthropic_loop.py`**, **`server/src/index.ts`**) and bundle size (Vite already warns on large chunks).

**Exit criteria:** CI runs linters; no new broad refactors until this phase is stable for a week.

---

## Phase 2 — Structure without changing behavior

**Goal:** Smaller files and clearer boundaries; behavior and tests unchanged.

### Python (FastAPI)

1. **Split `app.py`** — Move route groups into routers, e.g. `routers/chat.py`, `routers/threads.py`, `routers/cursor.py`, `deps.py` (auth, session), `schemas.py` (Pydantic models).
2. **Centralize config** — Keep **`get_settings()`** as the single non-secret config path; ensure env parsing stays in one place when adding routers.
3. **DB access** — Keep **`repo`** as the persistence layer; avoid new SQL in route handlers; add thin **service** functions only where orchestration grows (chat lifecycle, thread lifecycle).

### TypeScript

4. **Split Express** — Extract middleware (API key, proxy helpers), route modules, and shared types from **`server/src/index.ts`**.
5. **Split React** — Break **`App.tsx`** into hooks (`useThreads`, `useChatStream`), layout components, and API client module(s); keep props/data flow explicit.

**Exit criteria:** Test suite still green; diff is mostly moves and imports; optional snapshot/API contract test if you add one.

---

## Phase 3 — Performance and scalability (targeted)

**Goal:** Fix measured problems, not theoretical ones.

### Client

1. **Bundle** — Code-split heavy deps (e.g. **syntax highlighter**, large markdown stacks) with `import()` + `React.lazy` / dynamic routes; set **`build.chunkSizeWarningLimit`** only after splitting, not instead of splitting.
2. **Network** — Audit duplicate fetches, thread list refresh storms, and SSE handling (reconnect, abort on unmount).

### Server / API

3. **SQLite** — Confirm **WAL**, connection pool settings, and that long-running streams do not hold DB locks longer than necessary (review session scope around **`stream_anthropic_with_tools`**).
4. **Streaming** — Ensure response headers and proxy buffering settings stay consistent (Express + Vite proxy already touch SSE-related headers).

### Python runtime

5. **Hot paths** — Profile **`anthropic_loop`** only if token/tool volume is high; avoid micro-optimizations in DB or JSON without profiling.

**Exit criteria:** Documented before/after for bundle size or a single backend metric you care about (p95 time to first SSE token, etc.).

---

## Phase 4 — Reliability and operations

**Goal:** Debuggable and operable in real environments.

1. **Structured logging** — Request/correlation id from Express → Python (header), log thread id and route (no secrets).
2. **Health** — **`GET /health`** (liveness) and optional **`/ready`** (DB reachable) on FastAPI; Express can proxy or expose its own minimal health.
3. **CORS** — Replace `allow_origins=["*"]` with env-driven allowed origins for non-local deployments.
4. **Rate limiting / abuse** — Optional middleware or reverse-proxy rules for public deployments (even simple IP or token bucket per API key).

**Exit criteria:** You can answer “what failed?” from logs in one place; deploy checklist mentions CORS and health URLs.

---

## Phase 5 — Testing depth

**Goal:** Confidence when refactoring further.

1. **Contract tests** — Stable JSON shapes for thread list, message list, and SSE event types the client relies on.
2. **E2E smoke** — Playwright (or similar): load UI, create thread, send message, wait for stream end (against stub or local stack).
3. **Coverage targets** — Raise coverage on **`repo`**, **`anthropic_loop`** tool execution paths, and **`execute_tool`** edge cases incrementally (no arbitrary 100% goal).

**Exit criteria:** E2E runs in CI (can be nightly if slow) or on PR with `workflow_dispatch`.

---

## Phase 6 — Productized agents and API surface

**Goal:** Align new capabilities (e.g. **`pm_agents`**) with the rest of the system.

1. **HTTP or tool integration** — Decide whether PM agents are **invoked via API**, **`delegate_to_agent` presets**, or CLI only; avoid duplicating Anthropic clients with divergent defaults.
2. **Async consistency** — If chat stays async, consider **`AsyncAnthropic`**-only paths for new multi-step flows to avoid blocking the event loop with sync clients.
3. **API versioning** — If external clients appear, introduce **`/v1/...`** or version headers before breaking changes.

**Exit criteria:** One documented way to run PM-style agents; env vars documented in **`.env.example`**.

---

## Phase 7 — Security and supply chain (ongoing)

**Goal:** Sustainable hygiene.

1. **Dependabot** — Already present for npm/Actions; evaluate **Python/uv** updates carefully (lockfile discipline).
2. **Secrets** — Audit that keys never log; rotate docs in **`docs/security.md`** when behavior changes.
3. **Pre-commit** — Optional: Ruff + ESLint on staged files for faster feedback than CI-only.

---

## Suggested week-by-week sequencing

| Week | Focus |
|------|--------|
| 1 | Phase 1 + start Phase 2 (split one layer: e.g. FastAPI routers only) |
| 2 | Finish Phase 2 (Express + React splits) |
| 3 | Phase 3 (bundle + one backend measurement) |
| 4 | Phase 4 (logging + health + CORS env) |
| 5+ | Phases 5–7 as needed |

---

## Principles to avoid rework

- **Refactor in small PRs** — One vertical slice (e.g. “threads routes only”) per PR when splitting **`app.py`**.
- **Measure before optimizing** — Especially JS bundle and DB contention.
- **Preserve public HTTP and SSE contracts** — Or bump version and **`CHANGELOG`** when you intentionally break them.
