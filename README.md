# Team of SWE

Threaded chat: **FastAPI** backend, **Express** proxy, **React** UI, Anthropic tool loops, optional Cursor Cloud agents, SQLite threads.

**Repo:** [github.com/mcmurtrya/team-of-SWE](https://github.com/mcmurtrya/team-of-SWE) · `git clone git@github.com:mcmurtrya/team-of-SWE.git`

## Prerequisites

- **Python 3.12** ([uv](https://docs.astral.sh/uv/))
- **Node.js** LTS and **npm**

## Run locally

1. **Environment** — copy [`.env.example`](.env.example) to `.env` and set at least **`API_KEY`** (shared secret for the Express proxy and Python API). Add **`ANTHROPIC_API_KEY`** for real model calls; optional keys are documented in `.env.example`.

2. **Install** (from repo root):

   ```bash
   npm install
   uv sync --group dev
   ```

3. **Start** everything:

   ```bash
   npm run dev
   ```

4. Open **http://127.0.0.1:5173** — the Vite app proxies `/api` to Express (**3000**), which forwards to FastAPI (**8000**).

| Service | URL |
|--------|-----|
| Web (Vite) | http://127.0.0.1:5173 |
| Express proxy | http://127.0.0.1:3000 |
| FastAPI | http://127.0.0.1:8000 |

Run layers separately when debugging: `uv run uvicorn team_cursor.app:app --host 127.0.0.1 --port 8000 --reload`, `npm run dev -w server`, `npm run dev -w client`.

## Common commands

| Command | Purpose |
|--------|---------|
| `npm run dev` | FastAPI + Express + Vite |
| `npm run test` | Python tests (`pytest`) |
| `npm run ci` | Same as CI: tests, OpenAPI check, client/server build, Playwright E2E |
| `npm run test:e2e` | Playwright only (expects a built client) |
| `npm run generate:api-types` | Regenerate `contracts/openapi.json` and client types after API changes |
| `npm run verify:api-contract` | Regenerate and fail if contract files drift |

SQLite data lives under **`data/`** (gitignored). Delete those files with the API stopped to reset the DB.

## Configuration

- **`.env`** — API keys and ports (see `.env.example`). Never commit `.env`.
- **`config/app.yaml`** — non-secret defaults (DB URL, orchestration limits, feature flags). Override with **`config/app.local.yaml`** (gitignored) or **`TEAM_CURSOR_*`** env vars.

## API notes

- Chat streams over **SSE** on **`POST /chat`** (or via Express **`POST /api/chat`**). The first event is **`meta`** with **`protocol_version`** (see `src/team_cursor/sse_protocol.py`). Bump **`SSE_PROTOCOL_VERSION`** and note it in **`CHANGELOG.md`** when the event contract changes.
- After changing FastAPI routes or models, run **`npm run generate:api-types`** and commit the updated contract files.

## Security

See **[`SECURITY.md`](SECURITY.md)** for reporting issues, secrets, and how auth / workspace sandboxing work.

## Contributing

See **[`CONTRIBUTING.md`](CONTRIBUTING.md)**. Open a PR after **`npm run ci`** passes locally.

## License

[MIT](LICENSE).
