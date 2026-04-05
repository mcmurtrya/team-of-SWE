"""Load config/app.yaml (+ optional app.local.yaml) with env overrides."""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field


class DatabaseSection(BaseModel):
    url: str = "sqlite:///./data/team_cursor.db"


class PathsSection(BaseModel):
    agent_workspace: str = "agent_workspace"


class OrchestrationSection(BaseModel):
    max_rounds: int = 8
    max_tool_calls: int = 32
    delegation_max_depth: int = 1
    # Approximate cap on prior-turn payload when building Anthropic `messages` (chars over DB rows).
    chat_history_max_chars: int = 80_000


class FeaturesSection(BaseModel):
    enable_cursor_tool: bool = False


class AppSettings(BaseModel):
    database: DatabaseSection = Field(default_factory=DatabaseSection)
    paths: PathsSection = Field(default_factory=PathsSection)
    orchestration: OrchestrationSection = Field(default_factory=OrchestrationSection)
    features: FeaturesSection = Field(default_factory=FeaturesSection)


def _deep_merge(a: dict[str, Any], b: dict[str, Any]) -> dict[str, Any]:
    out = dict(a)
    for k, v in b.items():
        if k in out and isinstance(out[k], dict) and isinstance(v, dict):
            out[k] = _deep_merge(out[k], v)
        else:
            out[k] = v
    return out


def _load_yaml_layers(repo_root: Path) -> dict[str, Any]:
    merged: dict[str, Any] = {}
    for name in ("app.yaml", "app.local.yaml"):
        path = repo_root / "config" / name
        if path.exists():
            merged = _deep_merge(merged, yaml.safe_load(path.read_text(encoding="utf-8")) or {})
    return merged


def _set_nested(data: dict[str, Any], parts: list[str], raw: str) -> None:
    cur: Any = data
    for p in parts[:-1]:
        cur = cur.setdefault(p, {})
    leaf = parts[-1]
    v: Any = raw
    low = raw.lower()
    if low in ("true", "false"):
        v = low == "true"
    else:
        try:
            v = int(raw)
        except ValueError:
            pass
    cur[leaf] = v


def _apply_team_cursor_env(data: dict[str, Any]) -> None:
    prefix = "TEAM_CURSOR_"
    for key, value in os.environ.items():
        if not key.startswith(prefix):
            continue
        parts = key[len(prefix) :].lower().split("__")
        if len(parts) >= 1 and parts[0]:
            _set_nested(data, parts, value)


@lru_cache(maxsize=1)
def get_settings() -> AppSettings:
    repo_root = Path(__file__).resolve().parents[2]
    yaml_data = _load_yaml_layers(repo_root)
    data = AppSettings.model_validate(yaml_data).model_dump()
    _apply_team_cursor_env(data)
    if db_url := os.environ.get("DATABASE_URL"):
        data.setdefault("database", {})["url"] = db_url
    return AppSettings.model_validate(data)


def clear_settings_cache() -> None:
    get_settings.cache_clear()
