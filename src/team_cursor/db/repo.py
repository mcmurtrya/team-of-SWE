from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from team_cursor.db.models import Message, Thread


def create_thread(session: Session, thread_id: str | None = None) -> Thread:
    tid = thread_id or str(uuid.uuid4())
    row = Thread(id=tid)
    session.add(row)
    session.flush()
    return row


def get_thread_or_none(session: Session, thread_id: str) -> Thread | None:
    return session.get(Thread, thread_id)


def append_message(
    session: Session,
    thread_id: str,
    role: str,
    content: str,
    *,
    tool_name: str | None = None,
    tool_call_id: str | None = None,
    extra: str | None = None,
) -> Message:
    msg = Message(
        id=str(uuid.uuid4()),
        thread_id=thread_id,
        role=role,
        content=content,
        tool_name=tool_name,
        tool_call_id=tool_call_id,
        extra_json=extra,
    )
    session.add(msg)
    session.flush()
    return msg


def list_threads(session: Session, *, limit: int = 50) -> list[dict[str, Any]]:
    stmt = select(Thread).order_by(Thread.created_at.desc()).limit(max(1, min(limit, 200)))
    rows = session.scalars(stmt).all()
    return [
        {
            "id": r.id,
            "title": r.title,
            "created_at": r.created_at.isoformat() if r.created_at else None,
            "updated_at": r.updated_at.isoformat() if r.updated_at else None,
        }
        for r in rows
    ]


def maybe_set_thread_title_from_first_message(session: Session, thread_id: str, user_text: str) -> None:
    """Set thread title from first user message when title is still null."""
    row = session.get(Thread, thread_id)
    if row is None or row.title is not None:
        return
    t = user_text.strip().replace("\n", " ")
    if not t:
        return
    if len(t) > 80:
        t = t[:79] + "…"
    row.title = t


def update_thread_title(session: Session, thread_id: str, title: str) -> bool:
    row = session.get(Thread, thread_id)
    if row is None:
        return False
    row.title = title[:512]
    session.flush()
    return True


def delete_thread(session: Session, thread_id: str) -> bool:
    row = session.get(Thread, thread_id)
    if row is None:
        return False
    session.delete(row)
    session.flush()
    return True


def list_messages(session: Session, thread_id: str) -> list[dict[str, Any]]:
    stmt = select(Message).where(Message.thread_id == thread_id).order_by(Message.created_at.asc())
    rows = session.scalars(stmt).all()
    return [
        {
            "id": m.id,
            "thread_id": m.thread_id,
            "role": m.role,
            "content": m.content,
            "created_at": m.created_at.isoformat() if m.created_at else None,
            "tool_name": m.tool_name,
            "tool_call_id": m.tool_call_id,
            "extra": m.extra_json,
        }
        for m in rows
    ]
