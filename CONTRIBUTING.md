# Contributing

Thanks for helping improve Team of SWE.

## Branch rulesets (GitHub)

[Rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) control whether collaborators can delete or force-push a branch and what must pass before updates land (for example CI and a linear history).

**Recommended for `main`:**

| Rule | Purpose |
|------|---------|
| **Restrict deletions** | Stops accidental deletion of the default branch. |
| **Restrict force pushes** | Blocks `git push --force` to the branch. |
| **Require workflows** | Require [`.github/workflows/ci.yml`](.github/workflows/ci.yml) to succeed (Python tests, OpenAPI check, builds, Playwright). The workflow job name reported as a check is **`ci`**. |
| **Require linear history** (optional) | Disallows merge commits on the branch; use **squash** or **rebase** merges in GitHub so history stays linear. |

**In the UI:** open **Settings → Rules → Rulesets → New branch ruleset**, target **Include default branch** (or explicitly `main`), then enable the rules above. You can add **Bypass list** entries (for example Repository admin) if you need an emergency override.

**With the API:** after [`gh auth login`](https://cli.github.com/) (token needs `admin:repo` or the `repo` scope for private repos), apply the checked-in payload:

```bash
gh api --method POST repos/mcmurtrya/team-of-SWE/rulesets \
  --input scripts/github-ruleset-protect-default-branch.json
```

If the repository is renamed or transferred, update `repository_id` in that JSON (numeric id from `gh api repos/:owner/:repo --jq .id`).

## Development setup

1. **Python 3.12+** and [**uv**](https://docs.astral.sh/uv/), **Node.js** LTS and **npm**.
2. Copy **`.env.example`** → **`.env`** and set **`API_KEY`** (and optional keys for Anthropic / Cursor per docs).
3. `npm install` at the repo root (workspaces install `client/` and `server/`).
4. `uv sync --group dev`

Usage, ports, and scripts: **[`README.md`](README.md)**.

## Before you open a PR

- Run **`npm run ci`** (pytest, OpenAPI contract check, client + server build, Playwright smoke).
- If you changed FastAPI routes or Pydantic models, run **`npm run generate:api-types`** and commit **`contracts/openapi.json`** and **`client/src/api/openapi-schema.ts`**.
- Do **not** commit **`.env`**, secrets, or local database files under **`data/`**.

## Code style

- **Python:** follow existing patterns in **`src/team_cursor/`**; tests live under **`tests/`**.
- **TypeScript (client / server):** match existing formatting and imports.

## License

By contributing, you agree that your contributions are licensed under the same terms as the project (**[LICENSE](LICENSE)** — MIT).
