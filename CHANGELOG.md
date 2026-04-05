# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html)
where practical for the API and configuration surface.

## [Unreleased]

### Added

- [`docs/REFACTOR_PLAN.md`](docs/REFACTOR_PLAN.md): phased plan for refactoring, optimization, and improvements.
- CI workflow (Python tests via uv, client production build, server TypeScript compile).
- Local development guide [`docs/DEV.md`](docs/DEV.md) and release notes [`docs/RELEASE.md`](docs/RELEASE.md).
- Root **`npm run ci`** script mirroring CI checks; **`.python-version`** (`3.12`); Dependabot for **npm** and **GitHub Actions**.

### Changed

- [`docs/ROADMAP.md`](docs/ROADMAP.md): notes that tickets 001–022 are complete.

## [0.1.0] - 2026-04-04

### Added

- Initial tracked release baseline: FastAPI chat and threads API, Express proxy, React client (threads UI, activity timeline, accessibility), tool loop and delegation, feature gating for Cursor agents, tests and documentation from the product roadmap phases 0–4.
