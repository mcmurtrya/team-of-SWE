"""Build Cursor Cloud prompt text for role-scoped Background Agents (orchestrator tools)."""

from __future__ import annotations

from team_cursor.role_prompts import ROLE_INSTRUCTION_BY_KEY

# Tool names registered for Anthropic; each launches a Cursor agent with the matching role.
CURSOR_ROLE_TOOL_NAMES: frozenset[str] = frozenset(
    {
        "cursor_agent_data_engineer",
        "cursor_agent_backend_lead",
        "cursor_agent_frontend_lead",
    },
)

TOOL_NAME_TO_ROLE_KEY: dict[str, str] = {
    "cursor_agent_data_engineer": "data_engineer",
    "cursor_agent_backend_lead": "backend_lead",
    "cursor_agent_frontend_lead": "frontend_lead",
}

_ROLE_DISPLAY_TITLE: dict[str, str] = {
    "data_engineer": "Data engineering & analytics",
    "backend_lead": "Backend & platform",
    "frontend_lead": "Frontend & UX",
}


def _orchestration_frame(role_key: str) -> str:
    title = _ROLE_DISPLAY_TITLE.get(role_key, role_key)
    return f"""=== HOW THIS RUN FITS IN THE SYSTEM ===
You are the **{title}** specialist in a **multi-agent setup**. A **parent orchestrator** (the main chat agent) delegated this task to you because it belongs in your domain—not in a generic catch-all pass.

**Authority & precedence**
- **Primary**: The **ASSIGNMENT FROM ORCHESTRATOR** section below is the contract for this run. Address every part of it; if something is impossible or unsafe, say so explicitly and do the next best bounded step.
- **Secondary**: **ADDITIONAL CONTEXT** adds stack notes, constraints, links, or org facts. If it reads "None provided.", infer what you reasonably can from the **repository** (files, README, configs, tests) and **list your assumptions** in your final summary so the orchestrator can correct them.
- **Conflicts**: If context and assignment disagree, follow the **assignment** unless it would break security or corrupt data—in that case, stop, explain, and suggest a fix.

**What to do in the repository**
- You run as a **Cursor Background Agent** on the configured **GitHub branch**. Prefer **small, reviewable** changes; match existing style, tests, and tooling already in the tree.
- If the assignment is **analysis or documentation only**, say that up front in your summary and still deliver the structured sections (mark implementation subsections N/A where appropriate).
- If the assignment is **implementation or refactor**, implement it; add or update tests when the repo’s norms expect them.

**Deliverables (both matter)**
1. **Work product**: Leave the repo in a coherent state (code, configs, docs, or explicit notes in-repo if that is the pattern).
2. **Final written summary**: Follow the **numbered sections** in the **ROLE** block below. If a section truly does not apply to this run, write **N/A** plus one line explaining why—do not omit sections silently.

**Safety**
- Do **not** commit secrets (API keys, tokens, private URLs). Use env vars and patterns the repo already uses.
- Do not disable security controls (auth, validation, sandboxing) without an explicit, justified note in the summary."""


def build_cursor_cloud_role_prompt(
    role_key: str,
    goal: str,
    task_context: str | None,
) -> str:
    """
    Single prompt string for Cursor `prompt.text` (API has no separate system channel).

    Embeds orchestration context, the same role instructions as `pm_agents` / `role_prompts`,
    optional context, and the orchestrator's assignment—with explicit precedence rules.
    """
    instruction = ROLE_INSTRUCTION_BY_KEY.get(role_key)
    if not instruction:
        raise ValueError(f"unknown role_key: {role_key!r}")

    ctx = (task_context or "").strip()
    if not ctx:
        ctx = (
            "None provided. Infer relevant stack, constraints, and conventions from the repository "
            "(README, package manifests, CI, configs, tests) and state assumptions in your summary."
        )

    goal_stripped = (goal or "").strip()
    if not goal_stripped:
        raise ValueError("goal must be non-empty")

    return f"""{_orchestration_frame(role_key)}

=== ROLE (your expertise, output shape, and section headings) ===
{instruction}

=== ADDITIONAL CONTEXT (from orchestrator; may be inferred-from-repo if marked) ===
{ctx}

=== ASSIGNMENT FROM ORCHESTRATOR (primary task for this run) ===
{goal_stripped}

=== CLOSING CHECKLIST ===
Before you finish: (1) Re-read the assignment and confirm each ask is addressed or explicitly deferred with reason; (2) Ensure your final message uses the ROLE section structure above; (3) Note any follow-ups the orchestrator should delegate elsewhere (other domains)."""


def cursor_role_label_for_tool(tool_name: str) -> str | None:
    """Human-readable role id for SSE (`data_engineer`, ...), or None if not a role tool."""
    return TOOL_NAME_TO_ROLE_KEY.get(tool_name)
