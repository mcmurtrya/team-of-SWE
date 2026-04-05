"""Project-manager role agents: data engineer, backend lead, and frontend lead.

Each agent follows the same pattern as a structured advisory template: system role,
project profile input, and fixed section headings in the model output."""

from __future__ import annotations

import os
from typing import Any, Mapping

from anthropic import Anthropic

from team_cursor.role_prompts import (
    BACKEND_LEAD_ROLE_INSTRUCTION,
    DATA_ENGINEER_ROLE_INSTRUCTION,
    FRONTEND_LEAD_ROLE_INSTRUCTION,
)


def call_llm(messages: list[dict[str, str]], *, max_tokens: int = 4096) -> str:
    """
    One-shot Claude completion. `messages` must include `system` and `user` roles.

    Uses ``ANTHROPIC_API_KEY`` and optional ``ANTHROPIC_MODEL`` (same defaults as ``anthropic_loop``).
    """
    api_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("ANTHROPIC_API_KEY is not set")

    client = Anthropic(api_key=api_key)
    model = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-20250514").strip()

    system = ""
    user_chunks: list[str] = []
    for m in messages:
        role = m.get("role", "")
        content = m.get("content", "")
        if role == "system":
            system = content
        elif role == "user":
            user_chunks.append(content)

    user_content = "\n\n".join(user_chunks) if user_chunks else ""
    response = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": user_content}],
    )
    parts: list[str] = []
    for block in list(response.content or []):
        if getattr(block, "type", None) == "text":
            parts.append(getattr(block, "text", "") or "")
    text = "".join(parts).strip()
    if not text:
        raise RuntimeError("model returned no text")
    return text


def _format_project_profile(profile: Mapping[str, Any]) -> str:
    """Render a project profile dict for user prompts (tolerant of missing keys)."""
    goals = profile.get("goals")
    if isinstance(goals, (list, tuple)):
        goals_s = ", ".join(str(g) for g in goals)
    else:
        goals_s = str(goals or "Not specified")

    interests = profile.get("interests")
    if isinstance(interests, (list, tuple)):
        interests_s = ", ".join(str(x) for x in interests)
    else:
        interests_s = str(interests or "Not specified")

    return f"""The following **project profile** is the main structured input. Treat it as authoritative where present; where a field is missing or vague, choose explicit defaults and mention them in your answer so reviewers can adjust.

=== PROJECT PROFILE ===
Name: {profile.get("name", "Unnamed")}
Team size (FTE): {profile.get("team_size", "N/A")}
Timeline: {profile.get("timeline", profile.get("investment_horizon", "N/A"))}
Primary goals: {goals_s}
Constraints / risk posture: {profile.get("risk_tolerance", profile.get("constraints", "N/A"))}
Tech interests / focus areas: {interests_s}
Current data landscape: {profile.get("data_landscape", profile.get("existing_portfolio", "None"))}
Current backend systems: {profile.get("backend_landscape", "None")}
Current frontend / UX state: {profile.get("frontend_landscape", "None")}
Stakeholders / users: {profile.get("stakeholders", "N/A")}
Notes: {profile.get("notes", "None")}"""


def data_engineer_agent(project_profile: Mapping[str, Any]) -> str:
    """
    Assesses data needs and proposes pipelines, storage, and governance for the project.

    Prompt positions the agent as a senior data engineer / analytics lead.

    Returns:
        Data engineering plan as a single string with fixed sections.
    """
    system_prompt = DATA_ENGINEER_ROLE_INSTRUCTION

    user_prompt = f"""Assess the following project from a data engineering perspective.

{_format_project_profile(project_profile)}

Based on this profile, provide your structured data engineering plan now."""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]
    return call_llm(messages)


def backend_lead_agent(project_profile: Mapping[str, Any]) -> str:
    """
    Assesses API, service boundaries, and operational posture for the backend.

    Prompt positions the agent as a staff+ backend / platform lead.

    Returns:
        Backend architecture and delivery guidance as a string.
    """
    system_prompt = BACKEND_LEAD_ROLE_INSTRUCTION

    user_prompt = f"""Assess the following project from a backend / platform perspective.

{_format_project_profile(project_profile)}

Based on this profile, provide your structured backend lead assessment now."""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]
    return call_llm(messages)


def frontend_lead_agent(project_profile: Mapping[str, Any]) -> str:
    """
    Assesses UI architecture, UX risks, and delivery for client-side work.

    Prompt positions the agent as a principal frontend / product engineer.

    Returns:
        Frontend and UX guidance as a string.
    """
    system_prompt = FRONTEND_LEAD_ROLE_INSTRUCTION

    user_prompt = f"""Assess the following project from a frontend / UX perspective.

{_format_project_profile(project_profile)}

Based on this profile, provide your structured frontend lead assessment now."""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]
    return call_llm(messages)
