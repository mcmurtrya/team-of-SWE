"""Tests for sandboxed workspace path handling."""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

os.environ.setdefault("API_KEY", "test-api-key")

from team_cursor.app import app  # noqa: E402
from team_cursor import workspace as ws  # noqa: E402

client = TestClient(app)


@pytest.fixture()
def tmp_workspace(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    root = tmp_path / "ws"
    root.mkdir()
    (root / "a.txt").write_text("hello", encoding="utf-8")
    sub = root / "sub"
    sub.mkdir()
    (sub / "b.md").write_text("# hi", encoding="utf-8")
    monkeypatch.setenv("AGENT_WORKSPACE_ROOT", str(root))
    return root


def test_resolve_safe_rejects_traversal(tmp_path: Path) -> None:
    w = tmp_path / "ws"
    w.mkdir()
    with pytest.raises(HTTPException) as exc:
        ws.resolve_safe(w, "../evil")
    assert exc.value.status_code == 400


def test_workspace_tree_lists_files(tmp_workspace: Path) -> None:
    r = client.get("/workspace/tree", headers={"X-API-Key": "test-api-key"})
    assert r.status_code == 200
    data = r.json()
    assert "entries" in data
    paths = {e["path"] for e in data["entries"]}
    assert "a.txt" in paths
    assert "sub" in paths
    assert "sub/b.md" in paths


def test_workspace_file_read(tmp_workspace: Path) -> None:
    r = client.get(
        "/workspace/file",
        params={"path": "sub/b.md"},
        headers={"X-API-Key": "test-api-key"},
    )
    assert r.status_code == 200
    assert r.json()["content"] == "# hi"


def test_workspace_file_traversal_rejected(tmp_workspace: Path) -> None:
    r = client.get(
        "/workspace/file",
        params={"path": "../../etc/passwd"},
        headers={"X-API-Key": "test-api-key"},
    )
    assert r.status_code == 400
