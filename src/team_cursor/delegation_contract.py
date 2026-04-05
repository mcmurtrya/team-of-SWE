"""Typed contract for `delegate_to_agent` (Phase 2 delegation).

- **goal**: Task description for the sub-agent.
- **use_cursor_cloud**: If true, try Cursor Cloud Background Agents (requires `features.enable_cursor_tool`, repo, API key).
- **repository** / **ref**: GitHub repo for Cursor Cloud; falls back to `CURSOR_DEFAULT_REPOSITORY` when omitted.
- **Depth**: Enforced via `ToolContext.delegation_depth` vs `orchestration.delegation_max_depth` (root depth is 0;
  a delegate run uses `child_delegate()` so the next `delegate_to_agent` sees a higher depth).

Success is always returned to the model as a **string** (tool_result content). Errors are strings starting with `error:`.
SSE carries structured `delegation_start` / `delegation_end` events with `delegation_id` correlating both.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class DelegateToAgentInput(BaseModel):
    goal: str = Field(..., min_length=1, max_length=32_000)
    use_cursor_cloud: bool = False
    repository: str | None = Field(None, max_length=2048)
    ref: str = Field("main", max_length=256)
