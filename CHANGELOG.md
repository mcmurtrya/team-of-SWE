# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html)
where practical for the API and configuration surface.

## [Unreleased]

### Added

- **Repository:** [MIT `LICENSE`](LICENSE), [`SECURITY.md`](SECURITY.md), [`CONTRIBUTING.md`](CONTRIBUTING.md); README sections for layout, publishing checklist, license; [`docs/security.md`](docs/security.md) links to security reporting.
- **Client UI:** dark / light / system theme (**`lib/uiPreferences.ts`**, **`html[data-theme]`**), comfortable vs compact density (**`html[data-density]`**), header controls; Prism **`oneDark`** for code blocks in dark mode; inline **`index.html`** script to reduce theme flash on load.
- **Client errors:** friendly copy and badges for SSE **`model hit max_tokens`** and **`max tool calls exceeded`** (**`lib/streamErrors.ts`**, **`ChatMessage.errorKey`**); hydration of older persisted **`Error: model hit max_tokens`** strings via **`mapMessages.ts`**.
- **Phase E (architecture roadmap):** Playwright smoke test (**`e2e/smoke.spec.ts`**), **`playwright.config.ts`**, **`npm run test:e2e`**, wired into **`npm run ci`** and GitHub Actions (Chromium install + E2E step).
- **Phase C (architecture roadmap):** **`POST /reports/pm-profile`** and Express **`POST /api/reports/pm-profile`** for **`pm_agents`**-style reports (`role` + `profile`); tests in **`tests/test_pm_reports_api.py`**.
- **Phase D (architecture roadmap):** SSE **`protocol_version`** on **`meta`** (`sse_protocol.py`), [`docs/SSE.md`](docs/SSE.md), release notes for protocol bumps.
- **Phase F (correlation):** **`X-Request-Id`** on chat (client → Express → FastAPI), Express **`[server]`** log line, CORS **`X-Request-Id`**, **`chat_stream_start`** logging; SSE **`error.request_id`** (`sse_protocol.error_event`) and UI line for failed turns; client attaches the same id on HTTP/network errors.
- **Phase B (architecture roadmap):** **`contracts/openapi.json`**, **`scripts/export_openapi.py`**, **`openapi-typescript`** output **`client/src/api/openapi-schema.ts`**, **`npm run generate:api-types`** / **`verify:api-contract`**, typed FastAPI **`response_model`s**, CI contract check.
- **Phase A (architecture roadmap):** prior thread messages are loaded from the DB and passed into Anthropic **`messages`** (`chat_history.py`, `orchestration.chat_history_max_chars`).
- [`docs/ARCHITECTURE_ROADMAP.md`](docs/ARCHITECTURE_ROADMAP.md): expands architecture analysis §9 (boundaries, gaps) into phased work (context, contracts, `pm_agents`, SSE, E2E, tracing).
- [`docs/REFACTOR_PLAN.md`](docs/REFACTOR_PLAN.md): phased plan for refactoring, optimization, and improvements.
- CI workflow (Python tests via uv, client production build, server TypeScript compile).
- Local development guide [`docs/DEV.md`](docs/DEV.md) and release notes [`docs/RELEASE.md`](docs/RELEASE.md).
- Root **`npm run ci`** script mirroring CI checks; **`.python-version`** (`3.12`); Dependabot for **npm** and **GitHub Actions**.

### Changed

- **GUI copy** for public clarity: header tagline, API key banner, threads panel subtitle, composer placeholder; **E2E** smoke asserts tagline text.
- [`docs/ROADMAP.md`](docs/ROADMAP.md): notes that tickets 001–022 are complete.

## [0.1.0] - 2026-04-04

### Added

- Initial tracked release baseline: FastAPI chat and threads API, Express proxy, React client (threads UI, activity timeline, accessibility), tool loop and delegation, feature gating for Cursor agents, tests and documentation from the product roadmap phases 0–4.
