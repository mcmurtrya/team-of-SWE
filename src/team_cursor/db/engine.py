from __future__ import annotations

from pathlib import Path

from sqlalchemy import create_engine, event, pool
from sqlalchemy.orm import sessionmaker

from team_cursor.db.models import Base
from team_cursor.settings import get_settings


def resolve_sqlite_url(repo_root: Path, url: str) -> str:
    """Turn sqlite:///./relative/path into an absolute sqlite URL and ensure parent dirs exist."""
    if url.startswith("sqlite:///./"):
        rel = url[len("sqlite:///./") :]
        abs_path = (repo_root / rel).resolve()
        abs_path.parent.mkdir(parents=True, exist_ok=True)
        return f"sqlite:///{abs_path}"
    return url


def make_engine(repo_root: Path):
    settings = get_settings()
    url = resolve_sqlite_url(repo_root, settings.database.url)
    connect_args = {}
    if url.startswith("sqlite"):
        connect_args["check_same_thread"] = False
    engine = create_engine(url, poolclass=pool.StaticPool, connect_args=connect_args)

    @event.listens_for(engine, "connect")
    def _sqlite_pragma(dbapi_conn, _):
        if url.startswith("sqlite"):
            cur = dbapi_conn.cursor()
            cur.execute("PRAGMA foreign_keys=ON")
            cur.close()

    return engine


def make_session_factory(repo_root: Path):
    engine = make_engine(repo_root)
    return engine, sessionmaker(bind=engine, autoflush=False, autocommit=False)


def init_db(engine) -> None:
    Base.metadata.create_all(bind=engine)
