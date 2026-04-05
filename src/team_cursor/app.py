"""FastAPI app: chat streaming, workspace, Cursor Cloud, SQLite threads."""

from __future__ import annotations

import asyncio
import json
import logging
import os
import uuid
from collections.abc import AsyncIterator, Mapping
from typing import Any, Literal
from contextlib import asynccontextmanager
from pathlib import Path

import httpx
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Header, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, ConfigDict, Field

from team_cursor import workspace as agent_workspace
from team_cursor.anthropic_loop import stream_anthropic_with_tools
from team_cursor.cursor_cloud import launch_agent, list_agents
from team_cursor.db import repo as db_repo
from team_cursor.db.engine import init_db, make_session_factory
from team_cursor.pm_agents import backend_lead_agent, data_engineer_agent, frontend_lead_agent
from team_cursor.settings import get_settings
from team_cursor.sse_protocol import meta_event

logger = logging.getLogger("team_cursor.chat")

_REPO_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(_REPO_ROOT / ".env")


@asynccontextmanager
async def lifespan(app: FastAPI):
    engine, SessionLocal = make_session_factory(_REPO_ROOT)
    init_db(engine)
    app.state.SessionLocal = SessionLocal
    yield
    engine.dispose()


app = FastAPI(title="team-cursor agents", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=32_000)
    thread_id: str | None = Field(None, description="Existing thread UUID; omit to create a new thread.")


class ThreadPatchRequest(BaseModel):
    title: str = Field(..., min_length=0, max_length=512)


class LaunchCursorAgentRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=64_000)
    repository: str | None = Field(
        None,
        description="GitHub repository URL (https). Defaults to CURSOR_DEFAULT_REPOSITORY.",
    )
    ref: str = "main"
    auto_create_pr: bool = False


class PmReportRequest(BaseModel):
    """Structured project profile for one-shot PM specialist reports (same prompts as `pm_agents` module)."""

    role: Literal["data_engineer", "backend_lead", "frontend_lead"]
    profile: dict[str, Any] = Field(
        default_factory=dict,
        description="Project fields (name, goals, timelines, landscapes, etc.); see `pm_agents._format_project_profile`.",
    )


class PmReportResponse(BaseModel):
    role: str
    report: str


def _run_pm_agent(role: str, profile: Mapping[str, Any]) -> str:
    if role == "data_engineer":
        return data_engineer_agent(profile)
    if role == "backend_lead":
        return backend_lead_agent(profile)
    if role == "frontend_lead":
        return frontend_lead_agent(profile)
    raise RuntimeError(f"unknown pm role: {role!r}")


# --- HTTP JSON responses (OpenAPI / client contract) ---


class ThreadSummaryOut(BaseModel):
    """One row in `GET /threads`."""

    model_config = ConfigDict(extra="ignore")

    id: str
    title: str | None = None
    created_at: str | None = None
    updated_at: str | None = None


class ThreadsListResponse(BaseModel):
    threads: list[ThreadSummaryOut]


class MessageRowOut(BaseModel):
    """One persisted chat or tool row from `GET /threads/{id}/messages`."""

    model_config = ConfigDict(extra="ignore")

    id: str
    thread_id: str
    role: str
    content: str
    created_at: str | None = None
    tool_name: str | None = None
    tool_call_id: str | None = None
    extra: str | None = None


class ThreadMessagesResponse(BaseModel):
    thread_id: str
    messages: list[MessageRowOut]


class ThreadPatchResponse(BaseModel):
    thread_id: str
    title: str


class ThreadDeleteResponse(BaseModel):
    thread_id: str
    deleted: bool


class FeaturesResponse(BaseModel):
    enable_cursor_tool: bool


class HealthResponse(BaseModel):
    status: str


class WorkspaceTreeEntry(BaseModel):
    path: str
    kind: str


class WorkspaceTreeResponse(BaseModel):
    entries: list[WorkspaceTreeEntry]


class WorkspaceFileResponse(BaseModel):
    path: str
    content: str


def _require_cursor_feature_enabled() -> None:
    """Reject Cursor Cloud HTTP API when disabled (secrets + outbound calls)."""
    if not get_settings().features.enable_cursor_tool:
        raise HTTPException(
            status_code=403,
            detail=(
                "Cursor Cloud features are disabled "
                "(set features.enable_cursor_tool or TEAM_CURSOR_FEATURES__ENABLE_CURSOR_TOOL=true)"
            ),
        )


def _require_cursor_api_key_env() -> None:
    if not os.environ.get("CURSOR_API_KEY", "").strip():
        raise HTTPException(
            status_code=500,
            detail="CURSOR_API_KEY not configured (set in .env; see .env.example)",
        )


def _http_status_to_http_exception(exc: httpx.HTTPStatusError) -> HTTPException:
    try:
        detail: object = exc.response.json()
    except Exception:
        detail = exc.response.text
    return HTTPException(status_code=502, detail=detail)


def _expected_api_key() -> str:
    key = os.environ.get("API_KEY")
    if not key:
        raise HTTPException(status_code=500, detail="API_KEY not configured")
    return key.strip().strip("\ufeff")


def verify_api_key(
    x_api_key: str | None = Header(None, alias="X-API-Key"),
    authorization: str | None = Header(None),
) -> None:
    expected = _expected_api_key()
    token = (x_api_key or "").strip().strip("\ufeff")
    if not token and authorization and authorization.lower().startswith("bearer "):
        token = authorization[7:].strip()
    if token != expected:
        raise HTTPException(status_code=401, detail="Unauthorized")


def _sse(data: dict) -> bytes:
    return b"data: " + json.dumps(data, ensure_ascii=False).encode("utf-8") + b"\n\n"


async def _stub_agent_stream(
    user_message: str,
    assistant_parts: list[str] | None = None,
) -> AsyncIterator[bytes]:
    """Placeholder when ANTHROPIC_API_KEY is not set (not a real LLM)."""
    yield _sse({"type": "tool_start", "name": "stub_echo"})
    t0 = "[stub] No ANTHROPIC_API_KEY in .env — add one and restart. Echoing: "
    yield _sse({"type": "token", "text": t0})
    if assistant_parts is not None:
        assistant_parts.append(t0)
    await asyncio.sleep(0.05)
    for word in user_message.split():
        piece = word + " "
        yield _sse({"type": "token", "text": piece})
        if assistant_parts is not None:
            assistant_parts.append(piece)
        await asyncio.sleep(0.03)
    yield _sse({"type": "file_written", "path": "example-output.txt"})
    yield _sse({"type": "tool_end", "name": "stub_echo"})
    yield _sse({"type": "done"})


async def _chat_stream_with_persistence(
    body: ChatRequest,
    *,
    request_id: str | None,
) -> AsyncIterator[bytes]:
    SessionLocal = app.state.SessionLocal
    session = SessionLocal()
    assistant_parts: list[str] = []
    thread_id: str | None = body.thread_id
    try:
        if not thread_id:
            thread_id = str(uuid.uuid4())
            db_repo.create_thread(session, thread_id)
        db_repo.append_message(session, thread_id, "user", body.message)
        db_repo.maybe_set_thread_title_from_first_message(session, thread_id, body.message)
        session.commit()

        if request_id:
            logger.info("chat_stream_start thread_id=%s request_id=%s", thread_id, request_id)

        yield _sse(meta_event(thread_id))

        if not os.environ.get("ANTHROPIC_API_KEY", "").strip():
            async for chunk in _stub_agent_stream(body.message, assistant_parts):
                yield chunk
            full = "".join(assistant_parts)
            if full:
                db_repo.append_message(session, thread_id, "assistant", full)
                session.commit()
        else:
            async for chunk in stream_anthropic_with_tools(
                _REPO_ROOT,
                body.message,
                session,
                thread_id,
                assistant_parts,
                request_id=request_id,
            ):
                yield chunk
    except HTTPException:
        session.rollback()
        raise
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


@app.get("/workspace/tree", response_model=WorkspaceTreeResponse)
def workspace_tree(_auth: None = Depends(verify_api_key)) -> WorkspaceTreeResponse:
    root = agent_workspace.workspace_root(_REPO_ROOT)
    raw = agent_workspace.list_tree(root)
    return WorkspaceTreeResponse(entries=[WorkspaceTreeEntry.model_validate(e) for e in raw])


@app.get("/workspace/file", response_model=WorkspaceFileResponse)
def workspace_file_read(
    path: str = Query(..., min_length=1, description="Path relative to workspace"),
    _auth: None = Depends(verify_api_key),
) -> WorkspaceFileResponse:
    root = agent_workspace.workspace_root(_REPO_ROOT)
    rel, content = agent_workspace.read_text_file(root, path)
    return WorkspaceFileResponse(path=rel, content=content)


@app.get("/threads", response_model=ThreadsListResponse)
def list_threads(
    limit: int = Query(50, ge=1, le=200),
    _auth: None = Depends(verify_api_key),
) -> ThreadsListResponse:
    SessionLocal = app.state.SessionLocal
    with SessionLocal() as session:
        raw = db_repo.list_threads(session, limit=limit)
        return ThreadsListResponse(threads=[ThreadSummaryOut.model_validate(r) for r in raw])


@app.patch("/threads/{thread_id}", response_model=ThreadPatchResponse)
def patch_thread(
    thread_id: str,
    body: ThreadPatchRequest,
    _auth: None = Depends(verify_api_key),
) -> ThreadPatchResponse:
    SessionLocal = app.state.SessionLocal
    title = body.title.strip() or "Untitled"
    with SessionLocal() as session:
        if not db_repo.update_thread_title(session, thread_id, title):
            raise HTTPException(status_code=404, detail="thread not found")
        session.commit()
    return ThreadPatchResponse(thread_id=thread_id, title=title)


@app.delete("/threads/{thread_id}", response_model=ThreadDeleteResponse)
def delete_thread_route(
    thread_id: str,
    _auth: None = Depends(verify_api_key),
) -> ThreadDeleteResponse:
    SessionLocal = app.state.SessionLocal
    with SessionLocal() as session:
        if not db_repo.delete_thread(session, thread_id):
            raise HTTPException(status_code=404, detail="thread not found")
        session.commit()
    return ThreadDeleteResponse(thread_id=thread_id, deleted=True)


@app.get("/threads/{thread_id}/messages", response_model=ThreadMessagesResponse)
def list_thread_messages(
    thread_id: str,
    _auth: None = Depends(verify_api_key),
) -> ThreadMessagesResponse:
    SessionLocal = app.state.SessionLocal
    with SessionLocal() as session:
        if db_repo.get_thread_or_none(session, thread_id) is None:
            raise HTTPException(status_code=404, detail="thread not found")
        raw = db_repo.list_messages(session, thread_id)
        return ThreadMessagesResponse(
            thread_id=thread_id,
            messages=[MessageRowOut.model_validate(m) for m in raw],
        )


@app.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(status="ok")


@app.get("/features", response_model=FeaturesResponse)
def features(_auth: None = Depends(verify_api_key)) -> FeaturesResponse:
    """Non-secret feature flags for authenticated clients (e.g. UI gating)."""
    return FeaturesResponse(enable_cursor_tool=get_settings().features.enable_cursor_tool)


@app.post("/reports/pm-profile", response_model=PmReportResponse)
def post_pm_profile_report(
    body: PmReportRequest,
    _auth: None = Depends(verify_api_key),
) -> PmReportResponse:
    """Generate a structured specialist report using the same prompts as `team_cursor.pm_agents` (non-streaming)."""
    if not os.environ.get("ANTHROPIC_API_KEY", "").strip():
        raise HTTPException(
            status_code=503,
            detail="ANTHROPIC_API_KEY not configured (required for PM reports)",
        )
    try:
        report = _run_pm_agent(body.role, body.profile)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return PmReportResponse(role=body.role, report=report)


@app.post("/chat")
async def chat(
    body: ChatRequest,
    _auth: None = Depends(verify_api_key),
    x_request_id: str | None = Header(
        None,
        alias="X-Request-Id",
        description="Optional client correlation id (logged server-side; forwarded by Express).",
    ),
) -> StreamingResponse:
    if body.thread_id:
        SessionLocal = app.state.SessionLocal
        with SessionLocal() as session:
            if db_repo.get_thread_or_none(session, body.thread_id) is None:
                raise HTTPException(status_code=404, detail="thread not found")
    rid = (x_request_id or "").strip()[:128] or None
    return StreamingResponse(
        _chat_stream_with_persistence(body, request_id=rid),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache, no-transform",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@app.post("/cursor/agents")
async def cursor_launch_agent(
    body: LaunchCursorAgentRequest,
    _auth: None = Depends(verify_api_key),
) -> dict[str, object]:
    _require_cursor_feature_enabled()
    _require_cursor_api_key_env()
    repo = (body.repository or os.environ.get("CURSOR_DEFAULT_REPOSITORY") or "").strip()
    if not repo:
        raise HTTPException(
            status_code=400,
            detail="repository is required in the body or set CURSOR_DEFAULT_REPOSITORY in the environment",
        )
    try:
        return await launch_agent(
            prompt=body.prompt,
            repository=repo,
            ref=body.ref,
            auto_create_pr=body.auto_create_pr,
        )
    except httpx.HTTPStatusError as exc:
        raise _http_status_to_http_exception(exc) from exc


@app.get("/cursor/agents")
async def cursor_list_agents(_auth: None = Depends(verify_api_key)) -> object:
    _require_cursor_feature_enabled()
    _require_cursor_api_key_env()
    try:
        return await list_agents()
    except httpx.HTTPStatusError as exc:
        raise _http_status_to_http_exception(exc) from exc
