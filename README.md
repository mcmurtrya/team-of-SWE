# team-cursor

FastAPI backend, Express proxy, and React client for threaded chat, tools, and optional Cursor integration.

## Quick start

1. Install [uv](https://docs.astral.sh/uv/) and Node.js (LTS).
2. `cp .env.example .env` and set **`API_KEY`**.
3. From the repo root: `npm install` then `uv sync --group dev`.
4. `npm run dev` — then open **http://127.0.0.1:5173** (Vite; API proxy on **3000**, Python on **8000**).

Full steps, ports, and troubleshooting: **[`docs/DEV.md`](docs/DEV.md)**.

## Documentation

| Doc | Purpose |
|-----|---------|
| [`docs/ROADMAP.md`](docs/ROADMAP.md) | Product plan and phases |
| [`docs/REFACTOR_PLAN.md`](docs/REFACTOR_PLAN.md) | Phased refactor and improvement plan |
| [`docs/DEV.md`](docs/DEV.md) | Local development |
| [`docs/security.md`](docs/security.md) | Keys, Cursor gating, workspace sandbox |
| [`docs/RELEASE.md`](docs/RELEASE.md) | Versioning and changelog |
| [`CHANGELOG.md`](CHANGELOG.md) | Release notes |
| [`tickets/`](tickets/README.md) | Ticket index |

## CI

On push/PR to `main` or `master`, GitHub Actions runs **`uv sync --locked --group dev`**, **`uv run pytest tests/`**, **`npm ci`**, **`npm run build -w client`**, and **`npm run build -w server`**. No secrets are required for these jobs.

After **`npm install`**, you can run the same Python tests and JS builds locally with **`npm run ci`** (omit **`npm ci`** if you already have `node_modules`).

**Python version:** **`3.12`** (see **`.python-version`**; `uv` and Actions use it via **`setup-uv`**).
