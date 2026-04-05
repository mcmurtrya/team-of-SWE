# Security notes

For **reporting vulnerabilities** in this open-source repository, see **[`SECURITY.md`](../SECURITY.md)** at the repo root.

## Authentication

- The HTTP API uses a shared **API key** (`API_KEY` / `X-API-Key`). Treat it like a password; never embed it in client bundles beyond what your dev setup requires (`VITE_API_KEY` is a deliberate tradeoff for local UI—production deployments should use a tighter model).

## Secrets and the browser

- **Anthropic**, **Cursor Cloud**, and **GitHub** credentials stay **server-side** only (environment or server config). The React app must not receive `CURSOR_API_KEY` or `ANTHROPIC_API_KEY`.

## PM specialist reports (`POST /reports/pm-profile`)

- Uses the same **API key** as other routes. **`ANTHROPIC_API_KEY`** must be set; otherwise the endpoint returns **503**.
- Each call runs a **one-shot** Anthropic completion (same prompts as `team_cursor.pm_agents`). Treat **`profile`** JSON as sensitive if it contains proprietary details; rate-limit at the edge in production if exposed publicly.

## Cursor Cloud

- Outbound calls to Cursor’s API (`GET/POST /cursor/agents`), **delegate_to_agent** with `use_cursor_cloud: true`, and the three specialist tools (**cursor_agent_data_engineer**, **cursor_agent_backend_lead**, **cursor_agent_frontend_lead**) are gated by **`features.enable_cursor_tool`** (default `false` in `config/app.yaml`). When disabled, those routes return **403** and delegation or role tools return an inline error string to the model.

## Workspace sandbox

- Agent file access is limited to the configured workspace directory (see `paths.agent_workspace` / `AGENT_WORKSPACE_ROOT`). All relative paths go through `resolve_safe` to block traversal. See the module docstring in `src/team_cursor/workspace.py` for the audited entry points.

## Configuration

- Prefer `config/app.yaml` for non-secrets; use `config/app.local.yaml` (gitignored) or `TEAM_CURSOR_*` env overrides. See `.env.example` for examples.
