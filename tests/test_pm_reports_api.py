"""HTTP API for PM specialist reports (`POST /reports/pm-profile`)."""

from __future__ import annotations

from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.engine.url import URL

from team_cursor.app import app
from team_cursor.settings import clear_settings_cache


@pytest.fixture
def report_client(tmp_path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setenv(
        "DATABASE_URL",
        URL.create("sqlite", database=str((tmp_path / "pm_reports.db").resolve())).render_as_string(
            hide_password=False
        ),
    )
    clear_settings_cache()
    with TestClient(app) as client:
        yield client


def test_pm_report_requires_anthropic_key(report_client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    r = report_client.post(
        "/reports/pm-profile",
        json={"role": "data_engineer", "profile": {"name": "Demo"}},
        headers={"X-API-Key": "test-api-key"},
    )
    assert r.status_code == 503
    assert "ANTHROPIC" in r.json()["detail"]


def test_pm_report_success_mocked_llm(report_client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", "fake-key-for-test")
    with patch("team_cursor.pm_agents.call_llm", return_value="## Report\n\nDone."):
        r = report_client.post(
            "/reports/pm-profile",
            json={"role": "backend_lead", "profile": {"name": "Svc"}},
            headers={"X-API-Key": "test-api-key"},
        )
    assert r.status_code == 200
    data = r.json()
    assert data["role"] == "backend_lead"
    assert "Done" in data["report"]


def test_pm_report_validation_rejects_invalid_role(report_client: TestClient) -> None:
    r = report_client.post(
        "/reports/pm-profile",
        json={"role": "invalid_role", "profile": {}},
        headers={"X-API-Key": "test-api-key"},
    )
    assert r.status_code == 422
