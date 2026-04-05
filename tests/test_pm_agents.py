"""Tests for project-manager role agents (prompt wiring; no live API)."""

from __future__ import annotations

from unittest.mock import patch

import pytest

from team_cursor import pm_agents


def _sample_profile() -> dict[str, object]:
    return {
        "name": "Checkout redesign",
        "team_size": 4,
        "timeline": "Q2",
        "goals": ["Reduce cart abandonment", "Improve mobile LCP"],
        "risk_tolerance": "Prefer stability; limited rewrite budget",
        "interests": ["React", "design systems", "A/B testing"],
        "data_landscape": "Snowflake + Segment",
        "backend_landscape": "Node + Postgres",
        "frontend_landscape": "Legacy jQuery + new React island",
        "stakeholders": "PM, Design, Compliance",
        "notes": "PCI scope for payments",
    }


@patch.object(pm_agents, "call_llm", return_value="ok")
def test_data_engineer_agent_invokes_llm_with_role_keywords(mock_llm) -> None:
    out = pm_agents.data_engineer_agent(_sample_profile())
    assert out == "ok"
    args, _kwargs = mock_llm.call_args
    messages = args[0]
    assert messages[0]["role"] == "system"
    assert "principal data engineer" in messages[0]["content"].lower()
    assert "Checkout redesign" in messages[1]["content"]
    assert "EFFORT ALLOCATION" in messages[0]["content"]


@patch.object(pm_agents, "call_llm", return_value="ok")
def test_backend_lead_agent_invokes_llm(mock_llm) -> None:
    out = pm_agents.backend_lead_agent(_sample_profile())
    assert out == "ok"
    args, _kwargs = mock_llm.call_args
    messages = args[0]
    assert "staff backend" in messages[0]["content"].lower()
    assert "ARCHITECTURE ALLOCATION" in messages[0]["content"]


@patch.object(pm_agents, "call_llm", return_value="ok")
def test_frontend_lead_agent_invokes_llm(mock_llm) -> None:
    out = pm_agents.frontend_lead_agent(_sample_profile())
    assert out == "ok"
    args, _kwargs = mock_llm.call_args
    messages = args[0]
    assert "principal frontend" in messages[0]["content"].lower()
    assert "EFFORT ALLOCATION" in messages[0]["content"]


def test_call_llm_requires_api_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="ANTHROPIC_API_KEY"):
        pm_agents.call_llm(
            [
                {"role": "system", "content": "s"},
                {"role": "user", "content": "u"},
            ]
        )
