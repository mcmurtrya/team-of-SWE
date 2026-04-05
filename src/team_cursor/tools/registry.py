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
        {
            "name": "cursor_agent_data_engineer",
            "description": (
                "Launch a Cursor Background Agent specialized as a principal data engineer / analytics lead. "
                "Use for pipelines, storage, governance, data quality, and data architecture. "
                "Requires features.enable_cursor_tool, CURSOR_API_KEY, and a GitHub repository (see goal/repository). "
                "Returns Cursor API JSON (agent id, etc.)."
            ),
            "input_schema": {
                "type": "object",
                "properties": {
                    "goal": {
                        "type": "string",
                        "description": "Concrete assignment for the data specialist (what to build, analyze, or document).",
                    },
                    "task_context": {
                        "type": "string",
                        "description": "Optional: stack, constraints, links, or repo notes for this run.",
                    },
                    "repository": {
                        "type": "string",
                        "description": "GitHub HTTPS URL (optional if CURSOR_DEFAULT_REPOSITORY is set).",
                    },
                    "ref": {
                        "type": "string",
                        "description": "Git ref (default main).",
                    },
                },
                "required": ["goal"],
            },
        },
        {
            "name": "cursor_agent_backend_lead",
            "description": (
                "Launch a Cursor Background Agent specialized as a staff backend / platform lead. "
                "Use for APIs, services, reliability, infra, and server-side design. "
                "Requires features.enable_cursor_tool, CURSOR_API_KEY, and a GitHub repository."
            ),
            "input_schema": {
                "type": "object",
                "properties": {
                    "goal": {"type": "string", "description": "Concrete backend assignment."},
                    "task_context": {
                        "type": "string",
                        "description": "Optional context (constraints, SLOs, stack).",
                    },
                    "repository": {"type": "string"},
                    "ref": {"type": "string"},
                },
                "required": ["goal"],
            },
        },
        {
            "name": "cursor_agent_frontend_lead",
            "description": (
                "Launch a Cursor Background Agent specialized as a principal frontend / UX lead. "
                "Use for UI architecture, accessibility, performance, and client-side delivery. "
                "Requires features.enable_cursor_tool, CURSOR_API_KEY, and a GitHub repository."
            ),
            "input_schema": {
                "type": "object",
                "properties": {
                    "goal": {"type": "string", "description": "Concrete frontend/UX assignment."},
                    "task_context": {
                        "type": "string",
                        "description": "Optional context (design constraints, browsers, frameworks).",
                    },
                    "repository": {"type": "string"},
                    "ref": {"type": "string"},
                },
                "required": ["goal"],
            },
        },
    ]
