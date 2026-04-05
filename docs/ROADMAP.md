# Product roadmap

Step-by-step plan to ship the remaining product slices: hardened persistence and tests, agent tooling, delegation, safe Cursor integration, UI polish, and operational hygiene. Order is **dependency-aware**—later phases assume earlier ones unless noted.

**Tickets:** Numbered work items (`TICKET-001` … `TICKET-022`) with acceptance criteria and dependencies live in [`tickets/`](../tickets/README.md).

---

## Phase 0 — Harden what exists

**Goal:** Confidence in threads, chat streaming, and the client so later features do not fight flaky baselines.

### 0.1 Automated tests

- Add **`tests/test_chat_integration.py`**: `TestClient` against `/chat` with `ANTHROPIC_API_KEY` unset (stub stream), assert SSE order (`meta` → `token`… → `done`), and DB rows for user + assistant after the stream completes.
- Add **404 coverage** for `POST /chat` with unknown `thread_id`.
- Optional: **`GET /threads/{id}/messages`** happy path + 404.

### 0.2 Manual QA checklist

- See [`SMOKE.md`](./SMOKE.md) for the versioned checklist (start API + Vite, chat, reload/hydration, **New chat**; optional file panel after tool writes).

### 0.3 Data hygiene

- Confirm **`data/`** and **`config/app.local.yaml`** remain ignored; add a one-line note in **`.env.example`** if anything is missing about backups or deleting `data/*.db` to reset.

---

## Phase 1 — Tool loop and agent core

**Goal:** Multi-step assistant behavior: model can call tools, receive results, and continue until completion (within configured limits).

### 1.1 Tool registry

- Define a single **registry** (name → callable + JSON schema or description) for workspace-safe tools already implied by the stack (e.g. read file, list tree, write file if allowed).
- Centralize **max rounds / max tool calls** from `orchestration` in settings (already in YAML).

### 1.2 Anthropic tool-use loop

- In the chat path, implement a **loop**: user message → model stream with `tools` → on `tool_use`, execute, append `tool_result`, continue until `end_turn` or limits hit.
- Map tool lifecycle to existing SSE events (`tool_start`, `tool_end`, `file_written`) where applicable.

### 1.3 Persistence

- Extend **`Message`** (or companion rows) if needed for **tool calls and results** so threads remain replayable and auditable.
- Ensure **list messages** API returns enough for the UI to render history (or a clear “tool-only” summary).

### 1.4 Tests

- Unit tests for the loop with **mocked** Anthropic responses (tool call → result → final text).
- Regression: stub stream path still works when no tools are invoked.

---

## Phase 2 — Delegation and subagents

**Goal:** Orchestrator can hand off work to a **delegate** (separate agent run or Cursor Cloud agent) with bounded depth and clear UX.

### 2.1 Contract

- Specify **`delegate_to_agent`** (or equivalent) payload: goal, constraints, **depth**, parent `thread_id` / correlation id.
- Enforce **`delegation_max_depth`** from settings; refuse or degrade gracefully when exceeded.

### 2.2 Backend

- Implement delegation **queue or sync** path: spawn child run, collect summary, return to parent loop.
- If using **Cursor Cloud**, map repository URL, branch, and API key usage server-side only.

### 2.3 Observability

- SSE events for **delegation start/end** (and optional progress) so the client can show sub-runs in the tool strip or a dedicated panel.

### 2.4 Tests

- Depth limit tests; mock delegate that returns fixed output; ensure parent transcript stores delegation boundaries.

---

## Phase 3 — Cursor tool gating and safety

**Goal:** Any integration that can mutate repos or call external Cursor APIs is **off by default** and explicitly enabled.

### 3.1 Config wiring

- Read **`features.enable_cursor_tool`** (and related flags if split) in all code paths that invoke Cursor APIs or dangerous tools.
- Surface a clear **403 or structured error** in API responses when disabled.

### 3.2 Least privilege

- Separate **read** vs **write** capabilities if the product needs browse-only mode.
- Audit **workspace path** validation on every tool entry point.

### 3.3 Documentation

- **`.env.example`**: document `TEAM_CURSOR_FEATURES__ENABLE_CURSOR_TOOL` and what it unlocks.
- See [`security.md`](./security.md) for keys, Cursor gating, and workspace sandbox notes.

---

## Phase 4 — UI polish

**Goal:** Production-feeling chat around threads, errors, and agent activity.

### 4.1 Threads UX

- Sidebar or dropdown: **recent threads**, switch thread, **rename** or delete (with confirm).
- Loading and error states for **message hydration** and **send** failures.

### 4.2 Agent activity

- Consolidate **tool steps**, delegation events, and streaming tokens into a readable timeline (collapsible tool blocks, timestamps optional).

### 4.3 Accessibility and layout

- Keyboard flow (composer focus, stop), focus management after errors, responsive tweaks for narrow viewports.

### 4.4 Empty and edge states

- Empty thread placeholder; explicit UI when **API key** is missing (already partially done); rate-limit or long-running delegation messaging.

---

## Phase 5 — Operations and CI

**Goal:** Repeatable quality gates and simple deploy story.

### 5.1 CI pipeline

- **Done:** GitHub Actions workflow **`.github/workflows/ci.yml`** — **`uv sync --locked --group dev`**, **`uv run pytest`**, **`npm ci`**, **`npm run build -w client`**, **`npm run build -w server`**. No secrets required.

### 5.2 Local dev ergonomics

- **Done:** Root **`npm run dev`** (see **`docs/DEV.md`**) runs API + Express + Vite; **`README.md`** summarizes ports and env.

### 5.3 Release hygiene

- **Done:** **`CHANGELOG.md`**, **`docs/RELEASE.md`**, version alignment across **`pyproject.toml`** and workspace **`package.json`** files.

---

## Suggested sequencing summary

| Order | Phase | Outcome |
|------:|--------|---------|
| 1 | **0** | Tests + smoke + data notes |
| 2 | **1** | Tool loop + persistence |
| 3 | **2** | Delegation |
| 4 | **3** | Cursor gating |
| 5 | **4** | UI polish |
| 6 | **5** | CI + ops |

Phases **3** and **4** can overlap (e.g. gating flags first, then UI to expose them). Phase **2** should follow **1** if delegation wraps the same agent loop.

---

## Roadmap status

**Tickets `TICKET-001` … `TICKET-022` are complete** (phases 0–5). Further work should be tracked with **new tickets** (or issues) and noted in [`CHANGELOG.md`](../CHANGELOG.md) when it ships.
