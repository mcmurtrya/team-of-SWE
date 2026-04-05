# Contributing

Thanks for helping improve Team Cursor.

## Development setup

1. **Python 3.12+** and [**uv**](https://docs.astral.sh/uv/), **Node.js** LTS and **npm**.
2. Copy **`.env.example`** → **`.env`** and set **`API_KEY`** (and optional keys for Anthropic / Cursor per docs).
3. `npm install` at the repo root (workspaces install `client/` and `server/`).
4. `uv sync --group dev`

Full local runbook: **[`docs/DEV.md`](docs/DEV.md)**.

## Before you open a PR

- Run **`npm run ci`** (pytest, OpenAPI contract check, client + server build, Playwright smoke).
- If you changed FastAPI routes or Pydantic models, run **`npm run generate:api-types`** and commit **`contracts/openapi.json`** and **`client/src/api/openapi-schema.ts`**.
- Do **not** commit **`.env`**, secrets, or local database files under **`data/`**.

## Code style

- **Python:** follow existing patterns in **`src/team_cursor/`**; tests live under **`tests/`**.
- **TypeScript (client / server):** match existing formatting and imports.

## License

By contributing, you agree that your contributions are licensed under the same terms as the project (**[LICENSE](LICENSE)** — MIT).
