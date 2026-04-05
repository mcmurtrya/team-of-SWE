# Team Cursor

Threaded chat with **FastAPI**, an **Express** API proxy, and a **React** client: workspace tools, Anthropic tool loops, optional **Cursor Cloud** agents, and SQLite-backed threads.

**License:** [MIT](LICENSE). **Security:** [SECURITY.md](SECURITY.md). **Contributing:** [CONTRIBUTING.md](CONTRIBUTING.md).

## Quick start

1. Install [uv](https://docs.astral.sh/uv/) and Node.js (LTS).
2. `cp .env.example .env` and set **`API_KEY`** (see [.env.example](.env.example) for optional keys).
3. From the repo root: `npm install` then `uv sync --group dev`.
4. `npm run dev` — open **http://127.0.0.1:5173** (Vite; Express **3000**, Python **8000**).

Details, ports, and troubleshooting: **[`docs/DEV.md`](docs/DEV.md)**.

## Repository layout

| Path | Role |
|------|------|
| `src/team_cursor/` | FastAPI app, Anthropic loop, tools, DB |
| `server/` | Express proxy (`/api` → Python) |
| `client/` | Vite + React UI |
| `contracts/` | OpenAPI snapshot (generated; CI checks drift) |
| `tests/` | Pytest suite |
| `e2e/` | Playwright smoke tests |

## Documentation

| Doc | Purpose |
|-----|---------|
| [`docs/DEV.md`](docs/DEV.md) | Local development |
| [`docs/SSE.md`](docs/SSE.md) | `/chat` SSE events and `protocol_version` |
| [`docs/security.md`](docs/security.md) | Keys, gating, workspace sandbox |
| [`docs/ARCHITECTURE_ROADMAP.md`](docs/ARCHITECTURE_ROADMAP.md) | Architecture roadmap and step-by-step plan |
| [`docs/ROADMAP.md`](docs/ROADMAP.md) | Product phases |
| [`docs/REFACTOR_PLAN.md`](docs/REFACTOR_PLAN.md) | Refactor and CI hygiene |
| [`docs/RELEASE.md`](docs/RELEASE.md) | Versioning |
| [`CHANGELOG.md`](CHANGELOG.md) | Release notes |

## CI

On push/PR to `main` or `master`, GitHub Actions runs Python tests, **`npm run verify:api-contract`**, production builds for client and server, and **Playwright** E2E. **No repository secrets** are required.

Locally, after `npm install`: **`npm run ci`** (same checks).

**Python:** **3.12** (`.python-version`).

## Before publishing this repo

- Confirm **`.env` is not tracked**: `git ls-files .env` should print nothing.
- Never commit real **Anthropic**, **Cursor**, or other API keys; use **`.env.example`** only in git.
- Optionally set the GitHub repository **About** description and enable **Security policy** (this repo includes `SECURITY.md`).
