# Security policy

## Reporting a vulnerability

Please **do not** open a public issue for undisclosed security problems.

- Use [GitHub Security Advisories](https://docs.github.com/en/code-security/security-advisories) (**Security** tab → **Report a vulnerability**) if the feature is enabled for this repository.
- Otherwise, contact the repository maintainers privately (for example via the email on their GitHub profile).

Include steps to reproduce, affected versions or commits, and impact if known.

## Secrets and configuration

- **Never commit** `.env`, API keys, or tokens. The repo’s **`.gitignore`** excludes `.env`; keep it that way.
- If a secret was ever committed or pushed, **rotate it immediately** at the provider (Anthropic, Cursor, etc.) and remove it from git history if needed ([`git filter-repo`](https://github.com/newren/git-filter-repo) or GitHub support for history rewrite).

See **[`docs/security.md`](docs/security.md)** for how authentication, workspace sandboxing, and optional integrations are designed.

## Supported versions

Security fixes are applied on the default branch (`main` / `master`) for the current development line. There is no separate LTS policy for **0.1.x**; upgrade by pulling latest.
