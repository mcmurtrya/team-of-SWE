"""Integration tests for /chat SSE and thread APIs (stub stream, no Anthropic key)."""

from __future__ import annotations

import json
import uuid
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.engine.url import URL

from team_cursor.app import app
from team_cursor.settings import clear_settings_cache


def _parse_sse(body: str) -> list[dict]:
    events: list[dict] = []
    for block in body.split("\n\n"):
        for line in block.split("\n"):
            if line.startswith("data:"):
                raw = line[5:].strip()
                if raw:
                    events.append(json.loads(raw))
    return events


@pytest.fixture
def chat_client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setenv("ANTHROPIC_API_KEY", "")
    db_path = tmp_path / "chat_integration.db"
    monkeypatch.setenv(
        "DATABASE_URL",
        URL.create("sqlite", database=str(db_path.resolve())).render_as_string(hide_password=False),
    )
    clear_settings_cache()
    with TestClient(app) as client:
        yield client


def test_chat_stub_stream_meta_tokens_done_and_persists_messages(chat_client: TestClient) -> None:
    r = chat_client.post(
        "/chat",
        json={"message": "hello world"},
        headers={"X-API-Key": "test-api-key"},
    )
    assert r.status_code == 200
    events = _parse_sse(r.text)
    types = [e.get("type") for e in events]
    assert types[0] == "meta"
    assert "thread_id" in events[0]
    assert events[0].get("protocol_version") == 1
    tid = str(events[0]["thread_id"])
    assert "token" in types
    assert types[-1] == "done"

    mr = chat_client.get(
        f"/threads/{tid}/messages",
        headers={"X-API-Key": "test-api-key"},
    )
    assert mr.status_code == 200
    data = mr.json()
    assert data["thread_id"] == tid
    msgs = data["messages"]
    assert len(msgs) >= 2
    roles = [m["role"] for m in msgs]
    assert "user" in roles and "assistant" in roles
    user_msg = next(m for m in msgs if m["role"] == "user")
    asst_msg = next(m for m in msgs if m["role"] == "assistant" and m["content"])
    assert user_msg["content"] == "hello world"
    assert "[stub]" in asst_msg["content"] or "hello" in asst_msg["content"]


def test_post_chat_unknown_thread_returns_404(chat_client: TestClient) -> None:
    r = chat_client.post(
        "/chat",
        json={"message": "hi", "thread_id": str(uuid.uuid4())},
        headers={"X-API-Key": "test-api-key"},
    )
    assert r.status_code == 404
    assert r.json()["detail"] == "thread not found"


def test_get_thread_messages_unknown_returns_404(chat_client: TestClient) -> None:
    r = chat_client.get(
        f"/threads/{uuid.uuid4()}/messages",
        headers={"X-API-Key": "test-api-key"},
    )
    assert r.status_code == 404
    assert r.json()["detail"] == "thread not found"
