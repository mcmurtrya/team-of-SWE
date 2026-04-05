"""Tests for Cursor feature gating and /features endpoint."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.engine.url import URL

from team_cursor.app import app
from team_cursor.settings import clear_settings_cache


@pytest.fixture
def api_client(tmp_path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setenv(
        "DATABASE_URL",
        URL.create("sqlite", database=str((tmp_path / "g.db").resolve())).render_as_string(hide_password=False),
    )
    clear_settings_cache()
    with TestClient(app) as client:
        yield client


def test_features_endpoint_reports_flag(monkeypatch: pytest.MonkeyPatch, api_client: TestClient) -> None:
    monkeypatch.setenv("TEAM_CURSOR_FEATURES__ENABLE_CURSOR_TOOL", "true")
    clear_settings_cache()
    r = api_client.get("/features", headers={"X-API-Key": "test-api-key"})
    assert r.status_code == 200
    assert r.json() == {"enable_cursor_tool": True}


def test_cursor_agents_get_403_when_feature_disabled(monkeypatch: pytest.MonkeyPatch, api_client: TestClient) -> None:
    monkeypatch.setenv("TEAM_CURSOR_FEATURES__ENABLE_CURSOR_TOOL", "false")
    monkeypatch.setenv("CURSOR_API_KEY", "fake-cursor-key")
    clear_settings_cache()
    r = api_client.get("/cursor/agents", headers={"X-API-Key": "test-api-key"})
    assert r.status_code == 403
    assert "disabled" in r.json()["detail"].lower()


def test_cursor_agents_post_403_when_feature_disabled(monkeypatch: pytest.MonkeyPatch, api_client: TestClient) -> None:
    monkeypatch.setenv("TEAM_CURSOR_FEATURES__ENABLE_CURSOR_TOOL", "false")
    monkeypatch.setenv("CURSOR_API_KEY", "fake-cursor-key")
    clear_settings_cache()
    r = api_client.post(
        "/cursor/agents",
        headers={"X-API-Key": "test-api-key"},
        json={"prompt": "hi", "repository": "https://github.com/a/b"},
    )
    assert r.status_code == 403
