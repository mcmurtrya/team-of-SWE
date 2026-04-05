"""Multi-round Anthropic chat with workspace tools, delegation, and DB persistence."""

from __future__ import annotations

import json
import os
import uuid
from collections.abc import AsyncIterator
from pathlib import Path

from anthropic import APIError, AsyncAnthropic
from sqlalchemy.orm import Session

from team_cursor.db import repo as db_repo
from team_cursor.delegation import run_delegate_to_agent
from team_cursor.settings import get_settings
from team_cursor.tools.context import ToolContext
from team_cursor.tools.execute import execute_tool
from team_cursor.tools.registry import anthropic_tool_definitions


def _sse(data: dict) -> bytes:
    return b"data: " + json.dumps(data, ensure_ascii=False).encode("utf-8") + b"\n\n"


def _block_to_dict(block: object) -> dict:
    model_dump = getattr(block, "model_dump", None)
    if callable(model_dump):
        return model_dump(mode="json", exclude_none=True)
    bt = getattr(block, "type", None)
    if bt == "text":
        return {"type": "text", "text": getattr(block, "text", "") or ""}
    if bt == "tool_use":
        return {
            "type": "tool_use",
            "id": getattr(block, "id", "") or "",
            "name": getattr(block, "name", "") or "",
            "input": getattr(block, "input", {}) or {},
        }
    raise TypeError(f"unsupported block type: {type(block)!r}")


async def stream_anthropic_with_tools(
    repo_root: Path,
    user_message: str,
    session: Session,
    thread_id: str,
    assistant_parts: list[str] | None = None,
) -> AsyncIterator[bytes]:
    """Call Claude with tools; persist assistant text, tool_use, and tool results to `session`."""
    settings = get_settings()
    max_rounds = max(1, settings.orchestration.max_rounds)
    max_tool_calls = max(1, settings.orchestration.max_tool_calls)

    model = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-20250514").strip()
    client = AsyncAnthropic(api_key=os.environ["ANTHROPIC_API_KEY"].strip())
    tools = anthropic_tool_definitions()
    ctx = ToolContext(repo_root=repo_root, delegation_depth=0)

    messages: list[dict] = [{"role": "user", "content": user_message}]
    tool_calls_used = 0
    round_ix = 0

    try:
        while round_ix < max_rounds:
            round_ix += 1
            response = await client.messages.create(
                model=model,
                max_tokens=4096,
                messages=messages,
                tools=tools,
            )

            stop = getattr(response, "stop_reason", None)
            content = list(response.content or [])

            if stop == "max_tokens":
                yield _sse({"type": "error", "detail": "model hit max_tokens"})
                break

            had_tool_use = False
            tool_result_payload: list[dict] = []

            for block in content:
                bt = getattr(block, "type", None)
                if bt == "text":
                    text = getattr(block, "text", "") or ""
                    if text and assistant_parts is not None:
                        assistant_parts.append(text)
                    if text:
                        db_repo.append_message(session, thread_id, "assistant", text)
                        session.commit()
                        yield _sse({"type": "token", "text": text})
                elif bt == "tool_use":
                    had_tool_use = True
                    if tool_calls_used >= max_tool_calls:
                        yield _sse({"type": "error", "detail": "max tool calls exceeded"})
                        stop = "limit"
                        break
                    tool_calls_used += 1
                    tid = getattr(block, "id", "") or ""
                    name = getattr(block, "name", "") or ""
                    raw_input = getattr(block, "input", {}) or {}
                    if not isinstance(raw_input, dict):
                        raw_input = {}

                    delegation_id: str | None = str(uuid.uuid4()) if name == "delegate_to_agent" else None
                    extra_payload: dict = {"input": raw_input, "delegation_depth": ctx.delegation_depth}
                    if delegation_id is not None:
                        extra_payload["delegation_id"] = delegation_id
                    extra = json.dumps(extra_payload, ensure_ascii=False)
                    db_repo.append_message(
                        session,
                        thread_id,
                        "assistant",
                        "",
                        tool_name=name,
                        tool_call_id=tid,
                        extra=extra,
                    )
                    session.commit()

                    if name == "delegate_to_agent":
                        mode = (
                            "cursor_cloud"
                            if bool(raw_input.get("use_cursor_cloud"))
                            else "in_process"
                        )
                        yield _sse(
                            {
                                "type": "delegation_start",
                                "delegation_id": delegation_id,
                                "thread_id": thread_id,
                                "depth": ctx.delegation_depth,
                                "mode": mode,
                            },
                        )

                    yield _sse({"type": "tool_start", "name": name})

                    if name == "delegate_to_agent":
                        result = await run_delegate_to_agent(ctx, client, model, raw_input)
                    else:
                        result = execute_tool(ctx, name, raw_input)

                    db_repo.append_message(
                        session,
                        thread_id,
                        "tool",
                        result,
                        tool_name=name,
                        tool_call_id=tid,
                    )
                    session.commit()
                    yield _sse({"type": "tool_end", "name": name})

                    if name == "delegate_to_agent" and delegation_id is not None:
                        ok = not result.startswith("error:")
                        yield _sse(
                            {
                                "type": "delegation_end",
                                "delegation_id": delegation_id,
                                "thread_id": thread_id,
                                "status": "ok" if ok else "error",
                                "detail": None if ok else result,
                            },
                        )

                    tool_result_payload.append(
                        {
                            "type": "tool_result",
                            "tool_use_id": tid,
                            "content": result,
                        },
                    )

            if stop == "limit":
                break

            if had_tool_use and tool_result_payload:
                messages.append(
                    {"role": "assistant", "content": [_block_to_dict(b) for b in content]},
                )
                messages.append({"role": "user", "content": tool_result_payload})
                continue

            break

        yield _sse({"type": "done"})
    except APIError as exc:
        yield _sse({"type": "error", "detail": str(exc)})
        yield _sse({"type": "done"})
    except Exception as exc:  # noqa: BLE001
        yield _sse({"type": "error", "detail": str(exc)})
        yield _sse({"type": "done"})
