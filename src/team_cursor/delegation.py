"""Run `delegate_to_agent`: in-process Claude sub-call or optional Cursor Cloud launch."""

from __future__ import annotations

import json
import os
from typing import Any

import httpx
from anthropic import AsyncAnthropic
from pydantic import ValidationError

from team_cursor.cursor_cloud import launch_agent
from team_cursor.delegation_contract import DelegateToAgentInput
from team_cursor.settings import get_settings
from team_cursor.tools.context import ToolContext


def _extract_text_from_message_content(content: object) -> str:
    parts: list[str] = []
    blocks = list(content or [])
    for block in blocks:
        bt = getattr(block, "type", None)
        if bt == "text":
            parts.append(getattr(block, "text", "") or "")
    return "".join(parts).strip()


async def run_delegate_to_agent(
    ctx: ToolContext,
    client: AsyncAnthropic,
    model: str,
    raw_input: dict[str, Any],
) -> str:
    """Execute delegation; returns text for tool_result (never raises for model-visible failures)."""
    settings = get_settings()
    max_d = max(0, settings.orchestration.delegation_max_depth)
    if ctx.delegation_depth >= max_d:
        return f"error: delegation depth limit reached (delegation_max_depth={max_d})"

    try:
        parsed = DelegateToAgentInput.model_validate(raw_input)
    except ValidationError as exc:
        return f"error: invalid delegate_to_agent input: {exc}"

    if parsed.use_cursor_cloud:
        return await _run_cursor_cloud_delegate(parsed)

    return await _run_in_process_sub_agent(client, model, parsed.goal)


async def _run_in_process_sub_agent(client: AsyncAnthropic, model: str, goal: str) -> str:
    """Single follow-up call with no tools (avoids recursive delegate in the sub-run)."""
    try:
        response = await client.messages.create(
            model=model,
            max_tokens=2048,
            system=(
                "You are a focused sub-agent working on one delegated task. "
                "Reply with a concise result: findings, answer, or clear error. No preamble."
            ),
            messages=[{"role": "user", "content": goal}],
        )
    except Exception as exc:  # noqa: BLE001
        return f"error: sub-agent call failed: {exc}"

    text = _extract_text_from_message_content(getattr(response, "content", None))
    if not text:
        return "error: sub-agent returned no text"
    return text[:24_000]


async def _run_cursor_cloud_delegate(parsed: DelegateToAgentInput) -> str:
    settings = get_settings()
    if not settings.features.enable_cursor_tool:
        return "error: Cursor cloud delegation is disabled (set features.enable_cursor_tool)"

    repo = (parsed.repository or os.environ.get("CURSOR_DEFAULT_REPOSITORY") or "").strip()
    if not repo:
        return "error: repository is required for Cursor cloud (body or CURSOR_DEFAULT_REPOSITORY)"

    if not os.environ.get("CURSOR_API_KEY", "").strip():
        return "error: CURSOR_API_KEY not configured"

    try:
        out = await launch_agent(
            prompt=parsed.goal,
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
