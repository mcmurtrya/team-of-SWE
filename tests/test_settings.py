"""Tests for config loading and env overrides."""

from __future__ import annotations

import pytest

from team_cursor.settings import get_settings


def test_team_cursor_env_overrides_database_url(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TEAM_CURSOR_DATABASE__URL", "sqlite:///./data/custom.db")
    s = get_settings()
    assert s.database.url == "sqlite:///./data/custom.db"


def test_database_url_env_wins_over_team_cursor(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TEAM_CURSOR_DATABASE__URL", "sqlite:///./data/a.db")
    monkeypatch.setenv("DATABASE_URL", "sqlite:///./data/b.db")
    s = get_settings()
    assert s.database.url == "sqlite:///./data/b.db"
