"""Unit tests for DB row → Anthropic message history."""

from __future__ import annotations

from team_cursor.chat_history import (
    build_messages_with_history,
    prior_rows_excluding_current_user,
    rows_to_anthropic_messages,
    truncate_prior_rows,
)


def test_prior_rows_strips_matching_trailing_user() -> None:
    rows = [
        {"role": "user", "content": "a"},
        {"role": "assistant", "content": "b"},
        {"role": "user", "content": "c"},
    ]
    assert prior_rows_excluding_current_user(rows, "c") == rows[:-1]


def test_rows_to_anthropic_user_assistant_text() -> None:
    rows = [
        {"role": "user", "content": "hello"},
        {"role": "assistant", "content": "Hi there"},
    ]
    msgs = rows_to_anthropic_messages(rows)
    assert msgs == [
        {"role": "user", "content": "hello"},
        {"role": "assistant", "content": [{"type": "text", "text": "Hi there"}]},
    ]


def test_rows_to_anthropic_tool_round() -> None:
    rows = [
        {"role": "user", "content": "list files"},
        {
            "role": "assistant",
            "content": "",
            "tool_name": "list_workspace_tree",
            "tool_call_id": "call_1",
            "extra": '{"input": {"max_entries": 10}, "delegation_depth": 0}',
        },
        {"role": "tool", "content": '{"entries":[]}', "tool_call_id": "call_1", "tool_name": "list_workspace_tree"},
        {"role": "assistant", "content": "Done."},
    ]
    msgs = rows_to_anthropic_messages(rows)
    assert msgs[0] == {"role": "user", "content": "list files"}
    assert msgs[1]["role"] == "assistant"
    assert msgs[1]["content"][0]["type"] == "tool_use"
    assert msgs[1]["content"][0]["name"] == "list_workspace_tree"
    assert msgs[2]["role"] == "user"
    assert msgs[2]["content"][0]["type"] == "tool_result"
    assert msgs[3] == {"role": "assistant", "content": [{"type": "text", "text": "Done."}]}


def test_truncate_drops_oldest_until_budget() -> None:
    rows = [
        {"role": "user", "content": "x" * 100},
        {"role": "assistant", "content": "y" * 100},
        {"role": "user", "content": "z" * 50},
    ]
    out = truncate_prior_rows(rows, max_chars=200)
    assert len(out) < len(rows) or sum(len((r.get("content") or "")) for r in out) <= 200


def test_build_messages_with_history_appends_current_user() -> None:
    prior = [{"role": "user", "content": "old"}, {"role": "assistant", "content": "ack"}]
    msgs = build_messages_with_history(prior, "new", 100_000)
    assert msgs[-1] == {"role": "user", "content": "new"}
    assert msgs[0]["role"] == "user"
