"""Tests for delegation contract, depth limits, and stream integration (mocked Anthropic)."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import pytest
from sqlalchemy.engine.url import URL

from team_cursor.anthropic_loop import stream_anthropic_with_tools
from team_cursor.db import repo as db_repo
from team_cursor.db.engine import init_db, make_session_factory
from team_cursor.delegation import run_delegate_to_agent
from team_cursor.settings import clear_settings_cache
from team_cursor.tools.context import ToolContext


@pytest.fixture
def tmp_repo(tmp_path: Path) -> Path:
    (tmp_path / "agent_workspace").mkdir(parents=True, exist_ok=True)
    return tmp_path


def test_run_delegate_depth_limit_exceeded(monkeypatch: pytest.MonkeyPatch, tmp_repo: Path) -> None:
    monkeypatch.setenv("TEAM_CURSOR_ORCHESTRATION__DELEGATION_MAX_DEPTH", "0")
    clear_settings_cache()
    ctx = ToolContext(tmp_repo, delegation_depth=0)
    client = AsyncMock()

    async def _run() -> str:
        return await run_delegate_to_agent(ctx, client, "claude", {"goal": "task"})

    out = asyncio.run(_run())
    assert out.startswith("error:")
    assert "depth" in out.lower() or "limit" in out.lower()
    client.messages.create.assert_not_called()


def test_run_delegate_in_process_success(monkeypatch: pytest.MonkeyPatch, tmp_repo: Path) -> None:
    monkeypatch.setenv("TEAM_CURSOR_ORCHESTRATION__DELEGATION_MAX_DEPTH", "2")
    clear_settings_cache()
    ctx = ToolContext(tmp_repo, delegation_depth=0)
    client = AsyncMock()
    client.messages.create = AsyncMock(
        return_value=SimpleNamespace(
            content=[SimpleNamespace(type="text", text="Sub-agent result.")],
        ),
    )

    async def _run() -> str:
        return await run_delegate_to_agent(ctx, client, "claude", {"goal": "Summarize workspace."})

    out = asyncio.run(_run())
    assert out == "Sub-agent result."
    client.messages.create.assert_awaited()


def test_cursor_delegate_disabled_without_feature(monkeypatch: pytest.MonkeyPatch, tmp_repo: Path) -> None:
    monkeypatch.setenv("TEAM_CURSOR_ORCHESTRATION__DELEGATION_MAX_DEPTH", "2")
    clear_settings_cache()
    ctx = ToolContext(tmp_repo, delegation_depth=0)
    client = AsyncMock()

    async def _run() -> str:
        return await run_delegate_to_agent(
            ctx,
            client,
            "claude",
            {"goal": "Run in cloud", "use_cursor_cloud": True},
        )

    out = asyncio.run(_run())
    assert "disabled" in out.lower() or "cursor" in out.lower()
    client.messages.create.assert_not_called()


def test_delegate_stream_persists_delegation_id_in_extra(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", "fake-key-for-test")
    monkeypatch.setenv(
        "DATABASE_URL",
        URL.create("sqlite", database=str((tmp_path / "del.db").resolve())).render_as_string(hide_password=False),
    )
    clear_settings_cache()

    r1 = SimpleNamespace(
        stop_reason="tool_use",
        content=[
            SimpleNamespace(type="tool_use", id="toolu_d1", name="delegate_to_agent", input={"goal": "Do X"}),
        ],
    )
    r_sub = SimpleNamespace(
        stop_reason="end_turn",
        content=[SimpleNamespace(type="text", text="Delegated OK.")],
    )
    r2 = SimpleNamespace(
        stop_reason="end_turn",
        content=[SimpleNamespace(type="text", text="Thanks.")],
    )

    class FakeMessages:
        def __init__(self) -> None:
            self._q = [r1, r_sub, r2]

        async def create(self, **_kwargs):
            return self._q.pop(0)

    class FakeAnthropic:
        def __init__(self, *_a, **_k) -> None:
            self.messages = FakeMessages()

    engine, SessionLocal = make_session_factory(tmp_path)
    init_db(engine)
    try:
        with patch("team_cursor.anthropic_loop.AsyncAnthropic", FakeAnthropic):
            with SessionLocal() as session:
                db_repo.create_thread(session, "tid-del")
                session.commit()

                async def _collect() -> bytes:
                    parts: list[bytes] = []
                    async for chunk in stream_anthropic_with_tools(
                        tmp_path, "Please delegate", session, "tid-del"
                    ):
                        parts.append(chunk)
                    return b"".join(parts)

                raw = asyncio.run(_collect())
        assert b"delegation_start" in raw
        assert b"delegation_end" in raw

        with SessionLocal() as session:
            msgs = db_repo.list_messages(session, "tid-del")
        extras = [
            m.get("extra")
            for m in msgs
            if m.get("role") == "assistant" and m.get("tool_name") == "delegate_to_agent"
        ]
        assert extras
        payload = json.loads(extras[0] or "{}")
        assert "delegation_id" in payload
        assert payload.get("delegation_depth") == 0
    finally:
        engine.dispose()
