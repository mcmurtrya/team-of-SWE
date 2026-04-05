"""Client for Cursor Cloud (Background) Agents HTTP API.

Create an API key: Cursor dashboard → Agents → Settings → Integrations → User API key
(see https://cursor.com/agents).

Official docs (paths and fields may change): https://docs.cursor.com/en/background-agent/api/

Typical launch payload matches community examples:
  POST https://api.cursor.com/v0/agents
  Authorization: Bearer <CURSOR_API_KEY>
  { "prompt": { "text": "..." }, "source": { "repository": "<https github url>", "ref": "main" },
    "target": { "autoCreatePr": true } }
"""

from __future__ import annotations

import os
from typing import Any

import httpx

DEFAULT_BASE = "https://api.cursor.com/v0"


def _api_key() -> str:
    key = os.environ.get("CURSOR_API_KEY", "").strip()
    if not key:
        raise RuntimeError("CURSOR_API_KEY is not set")
    return key


def _base_url() -> str:
    return os.environ.get("CURSOR_API_BASE", DEFAULT_BASE).rstrip("/")


async def launch_agent(
    *,
    prompt: str,
    repository: str,
    ref: str = "main",
    auto_create_pr: bool = False,
    api_key: str | None = None,
    timeout_s: float = 120.0,
) -> dict[str, Any]:
    """Start a cloud agent on the given GitHub repository."""
    key = api_key or _api_key()
    body: dict[str, Any] = {
        "prompt": {"text": prompt},
        "source": {"repository": repository, "ref": ref},
    }
    if auto_create_pr:
        body["target"] = {"autoCreatePr": True}

    url = f"{_base_url()}/agents"
    async with httpx.AsyncClient(timeout=timeout_s) as client:
        response = await client.post(
            url,
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            json=body,
        )

    response.raise_for_status()
    payload: Any = response.json()
    if not isinstance(payload, dict):
        return {"raw": payload}
    return payload


async def list_agents(
    *,
    api_key: str | None = None,
    timeout_s: float = 60.0,
) -> Any:
    """List agents (GET /v0/agents). Confirm path against current Cursor API docs if this fails."""
    key = api_key or _api_key()
    url = f"{_base_url()}/agents"
    async with httpx.AsyncClient(timeout=timeout_s) as client:
        response = await client.get(
            url,
            headers={"Authorization": f"Bearer {key}", "Accept": "application/json"},
        )
    response.raise_for_status()
    return response.json()
