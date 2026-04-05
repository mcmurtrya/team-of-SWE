# Security notes

## Authentication

- The HTTP API uses a shared **API key** (`API_KEY` / `X-API-Key`). Treat it like a password; never embed it in client bundles beyond what your dev setup requires (`VITE_API_KEY` is a deliberate tradeoff for local UI—production deployments should use a tighter model).

## Secrets and the browser

- **Anthropic**, **Cursor Cloud**, and **GitHub** credentials stay **server-side** only (environment or server config). The React app must not receive `CURSOR_API_KEY` or `ANTHROPIC_API_KEY`.

## Cursor Cloud

- Outbound calls to Cursor’s API (`GET/POST /cursor/agents`) and **delegate_to_agent** with `use_cursor_cloud: true` are gated by **`features.enable_cursor_tool`** (default `false` in `config/app.yaml`). When disabled, those routes return **403** and delegation returns an inline error string to the model.

## Workspace sandbox

- Agent file access is limited to the configured workspace directory (see `paths.agent_workspace` / `AGENT_WORKSPACE_ROOT`). All relative paths go through `resolve_safe` to block traversal. See the module docstring in `src/team_cursor/workspace.py` for the audited entry points.

## Configuration

- Prefer `config/app.yaml` for non-secrets; use `config/app.local.yaml` (gitignored) or `TEAM_CURSOR_*` env overrides. See `.env.example` for examples.
