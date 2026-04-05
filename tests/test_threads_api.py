"""Tests for thread list, rename, and delete HTTP APIs."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.engine.url import URL

from team_cursor.app import app
from team_cursor.db import repo as db_repo
from team_cursor.db.engine import init_db, make_session_factory
from team_cursor.settings import clear_settings_cache


@pytest.fixture
def api_client(tmp_path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setenv(
        "DATABASE_URL",
        URL.create("sqlite", database=str((tmp_path / "threads.db").resolve())).render_as_string(hide_password=False),
    )
    clear_settings_cache()
    engine, SessionLocal = make_session_factory(tmp_path)
    init_db(engine)
    with SessionLocal() as session:
        db_repo.create_thread(session, "tid-one")
        db_repo.append_message(session, "tid-one", "user", "hello")
        session.commit()
    engine.dispose()
    with TestClient(app) as client:
        yield client


def test_list_threads(api_client: TestClient) -> None:
    r = api_client.get("/threads", headers={"X-API-Key": "test-api-key"})
    assert r.status_code == 200
    data = r.json()
    assert "threads" in data
    ids = {t["id"] for t in data["threads"]}
    assert "tid-one" in ids


def test_patch_thread_title(api_client: TestClient) -> None:
    r = api_client.patch(
        "/threads/tid-one",
        headers={"X-API-Key": "test-api-key"},
        json={"title": "Renamed chat"},
    )
    assert r.status_code == 200
    assert r.json()["title"] == "Renamed chat"


def test_delete_thread(api_client: TestClient) -> None:
    r = api_client.delete("/threads/tid-one", headers={"X-API-Key": "test-api-key"})
    assert r.status_code == 200
    r2 = api_client.get("/threads/tid-one/messages", headers={"X-API-Key": "test-api-key"})
    assert r2.status_code == 404


def test_patch_unknown_thread_404(api_client: TestClient) -> None:
    r = api_client.patch(
        "/threads/does-not-exist",
        headers={"X-API-Key": "test-api-key"},
        json={"title": "x"},
    )
    assert r.status_code == 404
