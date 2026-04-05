# Releases and versioning

## Version numbers

- **Canonical app version** lives in **`pyproject.toml`** (`[project].version`). Bump it when you cut a release users should recognize (e.g. packaged API or tagged snapshot).
- **Root and workspace `package.json`** files include a **`version`** field kept **in sync manually** with `pyproject.toml` so Node tooling and docs stay aligned. They do not drive the Python build by themselves.

## Git tags

- Prefer **annotated tags** matching the app version, e.g. `v0.1.0`.
- Tag after updating version fields and **`CHANGELOG.md`**.

## Changelog

- User-facing and operator-facing changes belong in **[`CHANGELOG.md`](../CHANGELOG.md)** at the repo root.
- Add entries under **`[Unreleased]`** during development; when tagging, rename that section to the version and date, then add a new empty `[Unreleased]` block.

## GitHub Releases (optional)

- You may publish release notes on GitHub from the same text as `CHANGELOG.md` for a given tag. The changelog file remains the durable source in the tree.

## SSE protocol (`/chat` stream)

- **`protocol_version`** is sent on the first **`meta`** event (see [`docs/SSE.md`](SSE.md)).
- **Bump `SSE_PROTOCOL_VERSION`** in `src/team_cursor/sse_protocol.py` when you add/remove/rename events or change required fields; document in **`CHANGELOG.md`** under **Breaking** if clients must change.
- Regenerate or update client expectations (`client/src/lib/sse.ts`) when types change.

## Breaking changes

Call these out **explicitly** in **`CHANGELOG.md`** (subsection **Breaking** when needed):

- **`POST /chat`** behavior, **SSE event types** or ordering, or client contract for streaming.
- **Environment variables** (renames, removal, new required vars).
- **Config file** shape under `config/` or defaults that affect deployments.

Security-sensitive operator notes may also be reflected in [`docs/security.md`](security.md) when behavior changes.
