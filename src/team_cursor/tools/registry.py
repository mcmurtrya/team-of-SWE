"""Anthropic tool definitions for the agent workspace and delegation."""

from __future__ import annotations

from typing import Any


def anthropic_tool_definitions() -> list[dict[str, Any]]:
    """Return tool specs for `client.messages.create(..., tools=...)`."""
    return [
        {
            "name": "read_workspace_file",
            "description": (
                "Read a UTF-8 text file from the agent workspace. "
                "Path is relative to the workspace root; path traversal is rejected."
            ),
            "input_schema": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Relative path (POSIX-style, e.g. sub/file.txt).",
                    },
                },
                "required": ["path"],
            },
        },
        {
            "name": "list_workspace_tree",
            "description": (
                "List files and directories under the agent workspace (paths relative to root). "
                "Use before read_workspace_file when you need to discover paths."
            ),
            "input_schema": {
                "type": "object",
                "properties": {
                    "max_entries": {
                        "type": "integer",
                        "description": "Optional cap on entries (default 500, max 2000).",
                    },
                },
                "required": [],
            },
        },
        {
            "name": "delegate_to_agent",
            "description": (
                "Delegate a focused sub-task to a sub-agent. "
                "Uses an in-process Claude call by default (no extra tools in the sub-run). "
                "Optional Cursor Cloud launch when use_cursor_cloud is true (requires feature flag and repo)."
            ),
            "input_schema": {
                "type": "object",
                "properties": {
                    "goal": {
                        "type": "string",
                        "description": "What the sub-agent should accomplish.",
                    },
                    "use_cursor_cloud": {
                        "type": "boolean",
                        "description": "If true, launch a Cursor Background Agent (needs repository and API keys).",
                    },
                    "repository": {
                        "type": "string",
                        "description": "GitHub HTTPS URL for Cursor Cloud (optional if CURSOR_DEFAULT_REPOSITORY is set).",
                    },
                    "ref": {
                        "type": "string",
                        "description": "Git ref (branch/tag) for Cursor Cloud (default main).",
                    },
                },
                "required": ["goal"],
            },
        },
    ]
