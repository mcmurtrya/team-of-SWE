"""Contract tests: OpenAPI shape and committed snapshot."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from team_cursor.app import app

_REPO_ROOT = Path(__file__).resolve().parents[1]


def test_openapi_includes_core_paths() -> None:
    paths = app.openapi()["paths"]
    assert "/chat" in paths
    assert "/threads" in paths
    assert "/threads/{thread_id}/messages" in paths
    assert "/health" in paths
    assert "/features" in paths
    assert "/reports/pm-profile" in paths


def test_openapi_thread_schemas_are_named() -> None:
    schemas = app.openapi().get("components", {}).get("schemas", {})
    assert "ThreadSummaryOut" in schemas
    assert "ThreadsListResponse" in schemas
    assert "MessageRowOut" in schemas
    assert "ThreadMessagesResponse" in schemas
    assert "PmReportRequest" in schemas
    assert "PmReportResponse" in schemas


def test_committed_openapi_matches_app() -> None:
    """Run `npm run generate:api-types` after changing routes or models."""
    path = _REPO_ROOT / "contracts" / "openapi.json"
    if not path.exists():
        pytest.skip("contracts/openapi.json not present")
    committed = json.loads(path.read_text(encoding="utf-8"))

    def _canonical(obj: object) -> str:
        return json.dumps(obj, sort_keys=True)

    assert _canonical(committed) == _canonical(app.openapi())
