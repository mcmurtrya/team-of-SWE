# Local development

## Prerequisites

- **Python 3.12+** and [**uv**](https://docs.astral.sh/uv/) (installs the virtualenv and runs the API).
- **Node.js 20+** (LTS recommended) and **npm** (workspaces install `server/` and `client/`).

## First-time setup (about 10 minutes)

1. Clone the repository and `cd` into it.

2. Copy environment template and set a shared API key (used by the Express proxy and accepted by the Python API):

   ```bash
   cp .env.example .env
   # Edit .env: set API_KEY to a non-empty secret string.
   ```

3. Install JavaScript dependencies from the **repository root** (npm workspaces):

   ```bash
   npm install
   ```

4. Install Python dependencies and verify tests:

   ```bash
   uv sync --group dev
   uv run pytest tests/
   ```

## Run everything (one command)

From the repository root:

```bash
npm run dev
```

This starts three processes via `concurrently`:

| Process | Role | Default URL |
|--------|------|----------------|
| **py** | FastAPI (`uvicorn`) | `http://127.0.0.1:8000` |
| **api** | Express proxy (API key gate, forwards to Python) | `http://127.0.0.1:3000` |
| **web** | Vite dev server | `http://127.0.0.1:5173` |

Open the **Vite** URL in the browser. The Vite config proxies `/api` to the Express server on port **3000**; Express talks to Python using `PYTHON_API_URL` (default `http://127.0.0.1:8000`).

### Environment files

- **`.env`** at the **repository root** is loaded by Vite (`envDir`), the Express server, and is the usual place for `API_KEY`, optional `ANTHROPIC_API_KEY`, and optional `PYTHON_API_URL` / `PORT`.
- See [`.env.example`](../.env.example) for variable names and short comments.

## Run services individually

Useful when debugging one layer:

```bash
# Terminal 1 — Python API
uv run uvicorn team_cursor.app:app --host 127.0.0.1 --port 8000 --reload

# Terminal 2 — Express
npm run dev -w server

# Terminal 3 — Vite
npm run dev -w client
```

## Reset local data

SQLite files live under `data/` (gitignored). To wipe threads and messages, stop the API, delete the database files, and restart. See [`docs/security.md`](security.md) for backup and data notes.

## SSE stream (`/chat`)

- Event reference and **`protocol_version`**: **[`docs/SSE.md`](SSE.md)**.
- Optional **`X-Request-Id`** on chat POST is forwarded by Express (logged as **`[server] proxy POST /chat X-Request-Id=…`** when set) and in Python **`chat_stream_start`**. SSE **`error`** events may repeat it as **`request_id`** for UI correlation (see [`docs/SSE.md`](SSE.md)).

## E2E smoke (Playwright)

- **`npm run test:e2e`** — builds the client, serves **`vite preview`** on port **4173**, runs **`e2e/`** specs (Chromium). First run: **`npx playwright install chromium`** (CI uses **`npx playwright install --with-deps chromium`**).
- In **CI** (`CI=true`), the client is already built, so only **`preview`** runs (same port).
- Current smoke asserts the app shell (**Team Cursor** heading, **New chat**); it does not depend on **`VITE_API_KEY`** so local builds with a key in **`.env`** still pass. A second spec checks that the **Theme** control sets **`html[data-theme="dark"]`** when **Dark** is chosen.

## Theme and density (client)

- **Theme** (header): **System** (default), **Light**, or **Dark**. Preference is stored in **`localStorage`** as **`team_cursor_theme`**. The resolved theme is applied on **`document.documentElement`** as **`data-theme="light"`** or **`data-theme="dark"`** (used for CSS variables and code-block highlighting). A small inline script in **`index.html`** applies the saved or system preference before the first paint to reduce flash when loading.
- **Density**: **Comfortable** (default) or **Compact** — **`localStorage`** key **`team_cursor_density`**; **`html[data-density="compact"]`** tightens padding and list heights.

## Chat history and the model

- The API **persists** every turn in SQLite. The streaming path loads **prior rows** (excluding the current user message) and passes them to Anthropic as **`messages`**, so multi-turn threads keep context.
- **Budget**: `orchestration.chat_history_max_chars` in `config/app.yaml` (default **80000**), overridable with **`TEAM_CURSOR_ORCHESTRATION__CHAT_HISTORY_MAX_CHARS`**. Oldest rows are dropped first while keeping **tool_use** / **tool** pairs intact.
- Truncation is **character-based** (approximate); very long threads may still hit model context limits—reduce the cap or summarize in product later if needed.

## PM reports (specialist structured output)

- **`POST /api/reports/pm-profile`** (via Express) → Python **`POST /reports/pm-profile`**. Body: **`{ "role": "data_engineer" | "backend_lead" | "frontend_lead", "profile": { ... } }`** (profile fields match **`pm_agents`** / project profile). Requires **`ANTHROPIC_API_KEY`**. Response: **`{ "role", "report" }`**.

## API contract (OpenAPI → TypeScript)

- **FastAPI** defines the HTTP contract. After changing routes or Pydantic models in **`src/team_cursor/app.py`**, regenerate artifacts:
  - **`npm run generate:api-types`** (repo root) — writes **`contracts/openapi.json`** and **`client/src/api/openapi-schema.ts`**.
- **`npm run verify:api-contract`** — same as generate, then **`git diff`** must be clean (used in **`npm run ci`**).
- The **Express** dev server exposes **`/api/...`** to the browser; Python routes are **`/chat`**, **`/threads`**, etc. Generated **`paths`** use the Python prefixes.

## Scripts reference (root `package.json`)

| Script | Description |
|--------|-------------|
| `npm run dev` | API + Express + Vite together |
| `npm run test` | `uv run pytest tests/` |
| `npm run ci` | Same checks as CI (after `npm install`): locked `uv sync`, pytest, verify API contract, client + server builds, Playwright smoke |
| `npm run test:e2e` | Playwright against production client build (`vite preview`) |
| `npm run generate:api-types` | Export OpenAPI + regenerate `client/src/api/openapi-schema.ts` |
| `npm run verify:api-contract` | Regenerate and assert no uncommitted drift in contract files |

The GitHub workflow also runs **`npm ci`** for a clean install; run that first if you need an exact match to CI.

## Further reading

- [Roadmap](ROADMAP.md), [Smoke checklist](SMOKE.md), [Security / operators](security.md), [Releases](RELEASE.md).
