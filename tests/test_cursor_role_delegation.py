"""Tests for Cursor role tools (prompt + delegation wiring; API mocked)."""

from __future__ import annotations

import asyncio
from unittest.mock import AsyncMock, patch

import pytest

from team_cursor.cursor_role_delegation import run_cursor_role_tool
from team_cursor.cursor_role_prompts import (
    CURSOR_ROLE_TOOL_NAMES,
    build_cursor_cloud_role_prompt,
)
from team_cursor.settings import clear_settings_cache
from team_cursor.tools.context import ToolContext


def test_build_prompt_contains_role_and_goal() -> None:
    p = build_cursor_cloud_role_prompt(
        "data_engineer",
        "Add dbt models for orders",
        "Postgres in prod",
    )
    assert "principal data engineer" in p.lower()
    assert "Add dbt models" in p
    assert "Postgres" in p
    assert "EFFORT ALLOCATION" in p or "effort allocation" in p.lower()
    assert "orchestrator" in p.lower()
    assert "ASSIGNMENT FROM ORCHESTRATOR" in p
    assert "CLOSING CHECKLIST" in p


def test_build_prompt_empty_context_explains_inference() -> None:
    p = build_cursor_cloud_role_prompt("backend_lead", "Harden the login API", None)
    assert "Infer" in p or "infer" in p
    assert "repository" in p.lower()


def test_cursor_role_tools_registered() -> None:
    assert len(CURSOR_ROLE_TOOL_NAMES) == 3
    assert "cursor_agent_data_engineer" in CURSOR_ROLE_TOOL_NAMES


@pytest.mark.parametrize("tool_name", sorted(CURSOR_ROLE_TOOL_NAMES))
def test_run_cursor_role_disabled_without_feature(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path,
    tool_name: str,
) -> None:
    monkeypatch.setenv("TEAM_CURSOR_ORCHESTRATION__DELEGATION_MAX_DEPTH", "2")
    monkeypatch.setenv("TEAM_CURSOR_FEATURES__ENABLE_CURSOR_TOOL", "false")
    clear_settings_cache()
    (tmp_path / "agent_workspace").mkdir(parents=True)
    ctx = ToolContext(tmp_path, delegation_depth=0)

    async def _go() -> str:
        return await run_cursor_role_tool(ctx, tool_name, {"goal": "Do work"})

    out = asyncio.run(_go())
    assert out.startswith("error:")
    assert "disabled" in out.lower() or "cursor" in out.lower()


def test_run_cursor_role_success_mocked(monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    monkeypatch.setenv("TEAM_CURSOR_ORCHESTRATION__DELEGATION_MAX_DEPTH", "2")
    monkeypatch.setenv("TEAM_CURSOR_FEATURES__ENABLE_CURSOR_TOOL", "true")
    monkeypatch.setenv("CURSOR_API_KEY", "test-key")
    monkeypatch.setenv("CURSOR_DEFAULT_REPOSITORY", "https://github.com/org/repo.git")
    clear_settings_cache()
    (tmp_path / "agent_workspace").mkdir(parents=True)
    ctx = ToolContext(tmp_path, delegation_depth=0)

    async def fake_launch(**_kwargs):
        return {"id": "agent-123", "status": "queued"}

    async def _go() -> str:
        with patch("team_cursor.cursor_role_delegation.launch_agent", new=fake_launch):
            return await run_cursor_role_tool(
                ctx,
                "cursor_agent_backend_lead",
                {"goal": "Harden the API", "task_context": "Python FastAPI"},
            )

    out = asyncio.run(_go())
    assert "agent-123" in out
