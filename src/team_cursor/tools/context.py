"""Execution context passed into workspace tools and delegation."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ToolContext:
    """Per-request tool execution context (thread-level delegation depth)."""

    repo_root: Path
    delegation_depth: int = 0

    def child_delegate(self) -> ToolContext:
        """Context for a nested delegate run (depth + 1)."""
        return ToolContext(repo_root=self.repo_root, delegation_depth=self.delegation_depth + 1)
