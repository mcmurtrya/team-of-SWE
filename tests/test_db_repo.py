"""Tests for SQLite thread/message persistence."""

from __future__ import annotations

from pathlib import Path

import pytest
from sqlalchemy.engine.url import URL

from team_cursor.db import repo as db_repo
from team_cursor.db.engine import init_db, make_session_factory


def test_create_thread_append_list(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    dbfile = tmp_path / "t.db"
    monkeypatch.setenv(
        "DATABASE_URL",
        URL.create("sqlite", database=str(dbfile.resolve())).render_as_string(hide_password=False),
    )
    engine, SessionLocal = make_session_factory(tmp_path)
    init_db(engine)
    try:
        with SessionLocal() as session:
            db_repo.create_thread(session, "tid-1")
            db_repo.append_message(session, "tid-1", "user", "hello")
            session.commit()
            msgs = db_repo.list_messages(session, "tid-1")
        assert len(msgs) == 1
        assert msgs[0]["role"] == "user"
        assert msgs[0]["content"] == "hello"
        assert msgs[0]["thread_id"] == "tid-1"
    finally:
        engine.dispose()
