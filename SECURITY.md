# Security policy

## Reporting a vulnerability

Please **do not** open a public issue for undisclosed security problems.

- Use [GitHub Security Advisories](https://docs.github.com/en/code-security/security-advisories) (**Security** tab → **Report a vulnerability**) if the feature is enabled for this repository.
- Otherwise, contact the repository maintainers privately (for example via the email on their GitHub profile).

Include steps to reproduce, affected versions or commits, and impact if known.

## Secrets and configuration

- **Never commit** `.env`, API keys, or tokens. The repo’s **`.gitignore`** excludes `.env`; keep it that way.
- If a secret was ever committed or pushed, **rotate it immediately** at the provider (Anthropic, Cursor, etc.) and remove it from git history if needed ([`git filter-repo`](https://github.com/newren/git-filter-repo) or GitHub support for history rewrite).

## Authentication

- The HTTP API uses a shared **API key** (`API_KEY` / `X-API-Key`). Treat it like a password; avoid embedding it in client bundles beyond what local dev needs (`VITE_API_KEY` is a deliberate tradeoff—production should use a tighter model).

## Secrets and the browser

- **Anthropic**, **Cursor Cloud**, and **GitHub** credentials stay **server-side** only. The React app must not receive `CURSOR_API_KEY` or `ANTHROPIC_API_KEY`.

## PM specialist reports (`POST /reports/pm-profile`)

- Uses the same **API key** as other routes. **`ANTHROPIC_API_KEY`** must be set; otherwise the endpoint returns **503**.
- Each call runs a **one-shot** Anthropic completion. Treat **`profile`** JSON as sensitive if it contains proprietary details; rate-limit at the edge in production if exposed publicly.

## Cursor Cloud

- Outbound Cursor API calls and **delegate_to_agent** with `use_cursor_cloud: true` are gated by **`features.enable_cursor_tool`** (default `false` in `config/app.yaml`). When disabled, those routes return **403** and delegation returns an inline error to the model.

## Workspace sandbox

- Agent file access is limited to the configured workspace directory (`paths.agent_workspace` / `AGENT_WORKSPACE_ROOT`). Relative paths use `resolve_safe` to block traversal. See **`src/team_cursor/workspace.py`** for entry points.

## Configuration

- Prefer **`config/app.yaml`** for non-secrets; use **`config/app.local.yaml`** (gitignored) or **`TEAM_CURSOR_*`** env overrides. See **`.env.example`**.

## Supported versions

Security fixes are applied on the default branch (`main` / `master`) for the current development line. There is no separate LTS policy for **0.1.x**; upgrade by pulling latest.
