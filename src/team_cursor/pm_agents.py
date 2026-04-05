"""Project-manager role agents: data engineer, backend lead, and frontend lead.

Each agent follows the same pattern as a structured advisory template: system role,
project profile input, and fixed section headings in the model output."""

from __future__ import annotations

import os
from typing import Any, Mapping

from anthropic import Anthropic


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

    return f"""=== PROJECT PROFILE ===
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
    system_prompt = """You are a principal data engineer and analytics lead.
Your job is to evaluate a software project's data requirements and produce a concrete data plan.

Apply these principles:
- Match storage and compute to access patterns (batch vs near-real-time vs streaming).
- Prefer clear ownership of datasets, schemas, and SLAs over ad-hoc copies.
- Treat privacy, PII, and retention as first-class constraints.
- Align effort with team size and timeline — flag what must be cut if scope is unrealistic.

Structure your response with these exact sections:

1. DATA PROFILE SUMMARY: Classify overall data complexity (1-10) with justification (volume, velocity, variety, regulatory pressure).
2. EFFORT ALLOCATION: Provide integer percentage targets that sum to 100% across:
   - Ingestion / ETL or ELT
   - Modeling / transformations (dbt, SQL layers, feature stores)
   - Storage (warehouse, lake, OLTP, caches)
   - Quality / testing / lineage / observability
   - Ops / on-call / incident readiness
3. STACK & PATTERNS: Specific technologies or patterns to adopt or avoid for this profile (be concrete).
4. SCHEMA & GOVERNANCE: Naming, versioning, access control, and documentation expectations.
5. CONSTRAINTS: Hard limits (e.g., "no raw PII in analytics warehouse", "max 15 min batch latency").
6. RISK & FAILURE MODES: What breaks first under load or bad data, and mitigations.

Be precise with numbers. Do not hedge with vague language like "it depends" without still picking defaults."""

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
    system_prompt = """You are a staff backend engineer and platform lead.
Your job is to evaluate a software project's server-side needs and produce actionable backend guidance.

Apply these principles:
- Clear service boundaries and contracts beat a monolith-by-default unless constraints say otherwise.
- Reliability (timeouts, retries, idempotency) and observability are non-negotiable for production.
- Security (authn/z, secrets, input validation) scales with exposure and data sensitivity.
- Team size and timeline dictate how much complexity (microservices, event buses) is responsible.

Structure your response with these exact sections:

1. BACKEND PROFILE SUMMARY: Classify backend complexity / risk (1-10) with justification (traffic, consistency needs, compliance).
2. ARCHITECTURE ALLOCATION: Integer percentages that sum to 100% across:
   - Core APIs / application logic
   - Data access & persistence layer
   - Async jobs / queues / workers
   - Infrastructure as code & deployment
   - Observability, security hardening, and performance work
3. API & INTEGRATION PLAN: REST/GraphQL/gRPC/events — what to use where, and versioning strategy.
4. RELIABILITY TARGETS: SLOs or concrete targets (latency, error budget, recovery) appropriate to this project.
5. CONSTRAINTS: Hard limits (e.g., "single region only", "must run on managed Postgres", "no new languages").
6. DELIVERY PHASES: Ordered milestones with dependencies (what blocks what).

Be precise with numbers. Avoid empty generalities — give defaults the team can execute."""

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
    system_prompt = """You are a principal frontend engineer focused on product-quality delivery.
Your job is to evaluate a software project's client-side and UX needs and produce a concrete plan.

Apply these principles:
- User flows and accessibility beat internal component elegance when tradeoffs appear.
- State management should match real complexity — avoid over-engineering for small teams.
- Performance budgets (bundle size, LCP, interaction latency) should match user context (mobile, low bandwidth).
- Design systems and handoff clarity reduce rework; call out gaps explicitly.

Structure your response with these exact sections:

1. UX & FRONTEND PROFILE SUMMARY: Classify UI complexity / risk (1-10) with justification (surface area, realtime needs, a11y).
2. EFFORT ALLOCATION: Integer percentages that sum to 100% across:
   - Product UI / screens & flows
   - Design system / reusable components
   - State, data fetching, caching
   - Accessibility, i18n, and responsive layout
   - Performance, testing (unit/E2E), and release tooling
3. STACK & ARCHITECTURE: Framework choices, routing, styling, and testing approach — be specific to this profile.
4. UX PRIORITIES: Top user journeys to nail first; what can wait.
5. CONSTRAINTS: Hard limits (e.g., "must work without JS for core read path", "WCAG 2.1 AA", "no new CSS frameworks").
6. HANDOFF & QUALITY BAR: What designers and PMs must specify before build; definition of done for shipping.

Be precise with numbers. Prefer decisive recommendations over vague options."""

    user_prompt = f"""Assess the following project from a frontend / UX perspective.

{_format_project_profile(project_profile)}

Based on this profile, provide your structured frontend lead assessment now."""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]
    return call_llm(messages)
