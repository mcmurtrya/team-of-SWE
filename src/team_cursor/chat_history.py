"""Build Anthropic `messages` from persisted thread rows (Phase A: model sees prior turns)."""

from __future__ import annotations

import json
from typing import Any


def _row_char_len(row: dict[str, Any]) -> int:
    c = row.get("content") or ""
    e = row.get("extra") or ""
    return len(str(c)) + len(str(e))


def _tool_input_from_extra(extra: str | None) -> dict[str, Any]:
    if not extra:
        return {}
    try:
        d = json.loads(extra)
        inp = d.get("input")
        if isinstance(inp, dict):
            return inp
    except (json.JSONDecodeError, TypeError):
        pass
    return {}


def _drop_first_row(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Remove the oldest row; if it is an assistant tool_use, also remove the matching tool result row."""
    if not rows:
        return []
    r0 = rows[0]
    rest = rows[1:]
    if r0.get("role") == "assistant" and r0.get("tool_name"):
        tid = r0.get("tool_call_id")
        if (
            rest
            and rest[0].get("role") == "tool"
            and (tid is None or rest[0].get("tool_call_id") == tid)
        ):
            return rest[1:]
    return rest


def truncate_prior_rows(
    rows: list[dict[str, Any]],
    max_chars: int,
) -> list[dict[str, Any]]:
    """
    Drop oldest rows until estimated character budget is met.
    Preserves tool_use/tool_result adjacency when dropping from the front.
    """
    if max_chars <= 0:
        return []
    out = list(rows)
    while out and sum(_row_char_len(r) for r in out) > max_chars:
        out = _drop_first_row(out)
        while out and out[0].get("role") == "tool":
            out = _drop_first_row(out)
    return out


def prior_rows_excluding_current_user(
    all_rows: list[dict[str, Any]],
    current_user_text: str,
) -> list[dict[str, Any]]:
    """
    Return persisted rows before the current turn's user message.

    The chat endpoint appends the current user message before streaming; the last row
    should match that message. If not (data drift), keep all rows except the last if it is user.
    """
    if not all_rows:
        return []
    last = all_rows[-1]
    if last.get("role") == "user" and (last.get("content") or "").strip() == current_user_text.strip():
        return all_rows[:-1]
    return all_rows


def rows_to_anthropic_messages(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    Convert DB message rows (chronological) into Anthropic `messages` format.

    Merges consecutive assistant text rows; groups assistant tool_use rows with following tool rows
    into one assistant + one user (tool_result) message pair per Anthropic API rules.
    """
    messages: list[dict[str, Any]] = []
    i = 0
    n = len(rows)

    while i < n:
        row = rows[i]
        role = row.get("role")

        if role == "user":
            content = row.get("content") or ""
            messages.append({"role": "user", "content": content})
            i += 1
            continue

        if role == "assistant" and not row.get("tool_name"):
            texts: list[str] = []
            while i < n and rows[i].get("role") == "assistant" and not rows[i].get("tool_name"):
                t = rows[i].get("content") or ""
                if t:
                    texts.append(t)
                i += 1
            merged = "\n\n".join(texts) if texts else ""
            if merged:
                messages.append({"role": "assistant", "content": [{"type": "text", "text": merged}]})
            continue

        if role == "assistant" and row.get("tool_name"):
            tool_use_blocks: list[dict[str, Any]] = []
            tool_results: list[dict[str, Any]] = []
            while i < n and rows[i].get("role") == "assistant" and rows[i].get("tool_name"):
                au = rows[i]
                i += 1
                if i >= n or rows[i].get("role") != "tool":
                    break
                tr = rows[i]
                i += 1
                tid = au.get("tool_call_id") or ""
                name = au.get("tool_name") or ""
                raw_in = _tool_input_from_extra(au.get("extra"))
                tool_use_blocks.append(
                    {
                        "type": "tool_use",
                        "id": tid,
                        "name": name,
                        "input": raw_in,
                    },
                )
                tool_results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": tid,
                        "content": tr.get("content") or "",
                    },
                )
            if tool_use_blocks:
                messages.append({"role": "assistant", "content": tool_use_blocks})
                messages.append({"role": "user", "content": tool_results})
            continue

        if role == "tool":
            # Orphan tool row — skip to avoid invalid API payloads.
            i += 1
            continue

        i += 1

    return messages


def build_messages_with_history(
    prior_rows: list[dict[str, Any]],
    current_user_message: str,
    max_history_chars: int,
) -> list[dict[str, Any]]:
    """Truncate prior rows, convert to Anthropic messages, append the current user turn."""
    trimmed = truncate_prior_rows(prior_rows, max_history_chars)
    history = rows_to_anthropic_messages(trimmed)
    return [*history, {"role": "user", "content": current_user_message}]
