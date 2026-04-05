# Manual smoke checklist

Run before a release or after large changes. Automated coverage lives in `tests/test_chat_integration.py` and related tests.

## Prerequisites

- Repo root `.env` with `API_KEY` and `VITE_API_KEY` matching (see `.env.example`).
- Dependencies: `uv sync`, `cd client && npm install` (or `npm ci`).

## Backend

1. Start the API (however you usually run it, e.g. `uv run uvicorn team_cursor.app:app --reload` with `PYTHONPATH`/`cwd` set for the package).
2. `GET /health` returns `{"status":"ok"}` (no auth).
3. With `X-API-Key`, `GET /workspace/tree` returns JSON with `entries` if the workspace exists.

## Client + proxy

1. Start Vite (`npm run dev` in `client/`) and the Express proxy if your dev script uses it.
2. Open the app in the browser; send a chat message.
3. Confirm the assistant replies (stub text if `ANTHROPIC_API_KEY` is unset).
4. Reload the page: prior messages should load for the same thread (session storage).
5. Click **New chat**, send again: a new thread should start (no prior messages).

## Optional

- If tools are enabled later: after a write, confirm the workspace file panel refreshes.
