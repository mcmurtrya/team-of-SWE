"""Unit tests for Anthropic tool loop (mocked API, no network)."""

from __future__ import annotations

import asyncio
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from sqlalchemy.engine.url import URL

from team_cursor.db import repo as db_repo
from team_cursor.db.engine import init_db, make_session_factory
from team_cursor.anthropic_loop import stream_anthropic_with_tools
from team_cursor.settings import clear_settings_cache


def _collect_stream(repo_root, message: str, session, thread_id: str) -> bytes:
    async def _run() -> bytes:
        parts: list[bytes] = []
        async for chunk in stream_anthropic_with_tools(repo_root, message, session, thread_id, None):
            parts.append(chunk)
        return b"".join(parts)

    return asyncio.run(_run())


def test_tool_use_then_assistant_text_persists_tool_rows(tmp_path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", "fake-key-for-test")
    monkeypatch.setenv(
        "DATABASE_URL",
        URL.create("sqlite", database=str((tmp_path / "db.sqlite").resolve())).render_as_string(
            hide_password=False
        ),
    )
    clear_settings_cache()

    r1 = SimpleNamespace(
        stop_reason="tool_use",
        content=[
            SimpleNamespace(type="tool_use", id="toolu_01", name="list_workspace_tree", input={}),
        ],
    )
    r2 = SimpleNamespace(
        stop_reason="end_turn",
        content=[
            SimpleNamespace(type="text", text="Done listing."),
        ],
    )

    class FakeMessages:
        def __init__(self, responses: list) -> None:
            self._responses = responses

        async def create(self, **_kwargs):
            return self._responses.pop(0)

    class FakeAnthropic:
        def __init__(self, *_a, **_k) -> None:
            self.messages = FakeMessages([r1, r2])

    engine, SessionLocal = make_session_factory(tmp_path)
    init_db(engine)
    try:
        with patch("team_cursor.anthropic_loop.AsyncAnthropic", FakeAnthropic):
            with SessionLocal() as session:
                db_repo.create_thread(session, "tid-loop")
                session.commit()
                raw = _collect_stream(tmp_path, "What files?", session, "tid-loop")
        assert b"tool_start" in raw
        assert b'"type": "done"' in raw or b'"done"' in raw

        with SessionLocal() as session:
            msgs = db_repo.list_messages(session, "tid-loop")
        roles = [m["role"] for m in msgs]
        assert "tool" in roles
        assert any(m["role"] == "assistant" and "Done listing" in m["content"] for m in msgs)
    finally:
        engine.dispose()


def test_second_turn_includes_prior_messages_in_api_payload(
    tmp_path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Phase A: Anthropic `messages` must contain earlier user/assistant turns."""
    monkeypatch.setenv("ANTHROPIC_API_KEY", "fake-key-for-test")
    monkeypatch.setenv(
        "DATABASE_URL",
        URL.create("sqlite", database=str((tmp_path / "db3.sqlite").resolve())).render_as_string(
            hide_password=False
        ),
    )
    clear_settings_cache()

    captured: list[list | None] = []

    r1 = SimpleNamespace(
        stop_reason="end_turn",
        content=[SimpleNamespace(type="text", text="First reply.")],
    )
    r2 = SimpleNamespace(
        stop_reason="end_turn",
        content=[SimpleNamespace(type="text", text="Second reply.")],
    )

    class FakeMessages:
        def __init__(self) -> None:
            self._responses = [r1, r2]

        async def create(self, *, messages=None, **_kwargs):
            captured.append(messages)
            return self._responses.pop(0)

    class FakeAnthropic:
        def __init__(self, *_a, **_k) -> None:
            self.messages = FakeMessages()

    engine, SessionLocal = make_session_factory(tmp_path)
    init_db(engine)
    try:
        with patch("team_cursor.anthropic_loop.AsyncAnthropic", FakeAnthropic):
            with SessionLocal() as session:
                db_repo.create_thread(session, "tid-mt")
                db_repo.append_message(session, "tid-mt", "user", "first question")
                session.commit()
                _collect_stream(tmp_path, "first question", session, "tid-mt")

                db_repo.append_message(session, "tid-mt", "assistant", "First reply.")
                session.commit()
                db_repo.append_message(session, "tid-mt", "user", "second question")
                session.commit()
                _collect_stream(tmp_path, "second question", session, "tid-mt")

        assert len(captured) == 2
        assert captured[0] == [{"role": "user", "content": "first question"}]
        assert captured[1] is not None
        assert len(captured[1]) == 3
        assert captured[1][0] == {"role": "user", "content": "first question"}
        assert captured[1][1]["role"] == "assistant"
        assert captured[1][2] == {"role": "user", "content": "second question"}
    finally:
        engine.dispose()


def test_text_only_round_no_tools(tmp_path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", "fake-key-for-test")
    monkeypatch.setenv(
        "DATABASE_URL",
        URL.create("sqlite", database=str((tmp_path / "db2.sqlite").resolve())).render_as_string(
            hide_password=False
        ),
    )
    clear_settings_cache()

    r1 = SimpleNamespace(
        stop_reason="end_turn",
        content=[SimpleNamespace(type="text", text="Hello.")],
    )

    class FakeMessages:
        async def create(self, **_kwargs):
            return r1

    class FakeAnthropic:
        def __init__(self, *_a, **_k) -> None:
            self.messages = FakeMessages()

    engine, SessionLocal = make_session_factory(tmp_path)
    init_db(engine)
    try:
        with patch("team_cursor.anthropic_loop.AsyncAnthropic", FakeAnthropic):
            with SessionLocal() as session:
                db_repo.create_thread(session, "tid-txt")
                session.commit()
                _collect_stream(tmp_path, "Hi", session, "tid-txt")

        with SessionLocal() as session:
            msgs = db_repo.list_messages(session, "tid-txt")
        assert any(m["role"] == "assistant" and m["content"] == "Hello." for m in msgs)
    finally:
        engine.dispose()
