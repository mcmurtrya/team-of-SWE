"""Sandboxed agent workspace: list and read files under AGENT_WORKSPACE_ROOT.

Security entry points (all paths must stay under the resolved workspace):
- ``workspace_root`` — resolves configurable root; creates directory if missing.
- ``resolve_safe`` — rejects empty, absolute, ``..`` segments; ensures result under workspace.
- ``list_tree`` — enumerates under ``workspace`` only (via ``rglob`` from root).
- ``read_text_file`` — uses ``resolve_safe`` then reads only regular files; size-capped.

HTTP routes: ``GET /workspace/tree``, ``GET /workspace/file`` (see ``app.py``).
Agent tools: ``read_workspace_file``, ``list_workspace_tree`` (``tools/execute.py``).

There is no server endpoint to write arbitrary files; future write tools must call ``resolve_safe``.
"""

from __future__ import annotations

import os
from pathlib import Path

from fastapi import HTTPException

MAX_TREE_ENTRIES = 5000
MAX_FILE_BYTES = 2 * 1024 * 1024


def workspace_root(repo_root: Path) -> Path:
    raw = os.environ.get("AGENT_WORKSPACE_ROOT", "").strip()
    if raw:
        root = Path(raw).expanduser().resolve()
    else:
        from team_cursor.settings import get_settings

        rel = get_settings().paths.agent_workspace
        root = (repo_root / rel).resolve()
    root.mkdir(parents=True, exist_ok=True)
    return root


def resolve_safe(workspace: Path, rel: str) -> Path:
    """Resolve a relative path; reject traversal and absolute paths."""
    rel = rel.strip().replace("\\", "/")
    if not rel or rel.startswith("/"):
        raise HTTPException(status_code=400, detail="invalid path")
    parts = [p for p in rel.split("/") if p]
    if ".." in parts:
        raise HTTPException(status_code=400, detail="invalid path")
    candidate = (workspace.joinpath(*parts)).resolve()
    w = workspace.resolve()
    try:
        candidate.relative_to(w)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="path outside workspace") from exc
    return candidate


def list_tree(workspace: Path) -> list[dict[str, str]]:
    entries: list[dict[str, str]] = []
    for p in sorted(workspace.rglob("*")):
        if len(entries) >= MAX_TREE_ENTRIES:
            break
        try:
            rel = p.relative_to(workspace).as_posix()
        except ValueError:
            continue
        kind = "dir" if p.is_dir() else "file"
        entries.append({"path": rel, "kind": kind})
    return entries


def read_text_file(workspace: Path, rel: str) -> tuple[str, str]:
    path = resolve_safe(workspace, rel)
    if not path.is_file():
        raise HTTPException(status_code=404, detail="not a file")
    size = path.stat().st_size
    if size > MAX_FILE_BYTES:
        raise HTTPException(status_code=413, detail="file too large")
    raw = path.read_bytes()
    text = raw.decode("utf-8", errors="replace")
    return rel, text
