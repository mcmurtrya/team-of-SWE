"""Execute registered workspace tools (not delegation — see `team_cursor.delegation`)."""

from __future__ import annotations

import json

from fastapi import HTTPException

from team_cursor import workspace as agent_workspace
from team_cursor.tools.context import ToolContext


def execute_tool(ctx: ToolContext, name: str, tool_input: object) -> str:
    """Run a workspace tool by name; returns a string for the model (errors as text)."""
    if not isinstance(tool_input, dict):
        return "error: invalid tool input (expected object)"

    repo_root = ctx.repo_root

    if name == "read_workspace_file":
        path = str(tool_input.get("path", "")).strip()
        if not path:
            return "error: path is required"
        try:
            root = agent_workspace.workspace_root(repo_root)
            _rel, text = agent_workspace.read_text_file(root, path)
            return _truncate(text, 24_000)
        except HTTPException as exc:
            return f"error: {exc.detail}"

    if name == "list_workspace_tree":
        max_entries = tool_input.get("max_entries", 500)
        try:
            n = int(max_entries)
        except (TypeError, ValueError):
            n = 500
        n = max(1, min(n, 2000))
        try:
            root = agent_workspace.workspace_root(repo_root)
            entries = agent_workspace.list_tree(root)[:n]
            payload = {"entries": entries}
            return _truncate(json.dumps(payload, ensure_ascii=False), 24_000)
        except HTTPException as exc:
            return f"error: {exc.detail}"

    return f"error: unknown tool {name!r}"


def _truncate(s: str, max_chars: int) -> str:
    if len(s) <= max_chars:
        return s
    return s[: max_chars - 20] + "\n… [truncated]"
