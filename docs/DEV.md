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

## Scripts reference (root `package.json`)

| Script | Description |
|--------|-------------|
| `npm run dev` | API + Express + Vite together |
| `npm run test` | `uv run pytest tests/` |
| `npm run ci` | Same checks as CI (after `npm install`): locked `uv sync`, pytest, client + server builds |

The GitHub workflow also runs **`npm ci`** for a clean install; run that first if you need an exact match to CI.

## Further reading

- [Roadmap](ROADMAP.md), [Smoke checklist](SMOKE.md), [Security / operators](security.md), [Releases](RELEASE.md).
