"""Launch Cursor Background Agents with fixed specialist roles (orchestrator tools)."""

from __future__ import annotations

import json
import os
from typing import Any

import httpx
from pydantic import BaseModel, Field, ValidationError

from team_cursor.cursor_cloud import launch_agent
from team_cursor.cursor_role_prompts import (
    TOOL_NAME_TO_ROLE_KEY,
    build_cursor_cloud_role_prompt,
)
from team_cursor.settings import get_settings
from team_cursor.tools.context import ToolContext


class CursorRoleToolInput(BaseModel):
    """Input for `cursor_agent_*` tools — same repo/ref pattern as `delegate_to_agent` Cursor path."""

    goal: str = Field(..., min_length=1, max_length=32_000)
    repository: str | None = Field(None, max_length=2048)
    ref: str = Field("main", max_length=256)
    task_context: str | None = Field(
        None,
        max_length=16_000,
        description="Optional repo/project notes for the specialist (constraints, stack, links).",
    )


async def run_cursor_role_tool(
    ctx: ToolContext,
    tool_name: str,
    raw_input: dict[str, Any],
) -> str:
    """Launch a Cursor cloud agent with role-specific prompt; returns JSON or error string."""
    settings = get_settings()
    max_d = max(0, settings.orchestration.delegation_max_depth)
    if ctx.delegation_depth >= max_d:
        return f"error: delegation depth limit reached (delegation_max_depth={max_d})"

    role_key = TOOL_NAME_TO_ROLE_KEY.get(tool_name)
    if not role_key:
        return f"error: not a cursor role tool: {tool_name!r}"

    try:
        parsed = CursorRoleToolInput.model_validate(raw_input)
    except ValidationError as exc:
        return f"error: invalid {tool_name} input: {exc}"

    if not settings.features.enable_cursor_tool:
        return "error: Cursor role agents are disabled (set features.enable_cursor_tool)"

    repo = (parsed.repository or os.environ.get("CURSOR_DEFAULT_REPOSITORY") or "").strip()
    if not repo:
        return "error: repository is required for Cursor role agents (body or CURSOR_DEFAULT_REPOSITORY)"

    if not os.environ.get("CURSOR_API_KEY", "").strip():
        return "error: CURSOR_API_KEY not configured"

    try:
        prompt = build_cursor_cloud_role_prompt(role_key, parsed.goal, parsed.task_context)
        out = await launch_agent(
            prompt=prompt,
            repository=repo,
            ref=parsed.ref,
            auto_create_pr=False,
        )
    except httpx.HTTPStatusError as exc:
        detail: object
        try:
            detail = exc.response.json()
        except Exception:
            detail = exc.response.text
        return f"error: Cursor API HTTP {exc.response.status_code}: {detail!s}"[:8000]
    except Exception as exc:  # noqa: BLE001
        return f"error: Cursor cloud launch failed: {exc}"

    try:
        return json.dumps(out, ensure_ascii=False)[:24_000]
    except (TypeError, ValueError):
        return str(out)[:24_000]
