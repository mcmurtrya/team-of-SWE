"""SSE event contract for `/chat` streams (see `docs/SSE.md`)."""

from __future__ import annotations

# Bump when adding/removing/renaming event types or changing required fields (see docs/RELEASE.md).
SSE_PROTOCOL_VERSION = 1


def meta_event(thread_id: str) -> dict[str, object]:
    """First event in every chat stream; includes protocol version for clients."""
    return {
        "type": "meta",
        "thread_id": thread_id,
        "protocol_version": SSE_PROTOCOL_VERSION,
    }


def error_event(detail: str, *, request_id: str | None = None) -> dict[str, object]:
    """SSE error payload; optional ``request_id`` for correlation with logs (``X-Request-Id``)."""
    out: dict[str, object] = {"type": "error", "detail": detail}
    if request_id:
        out["request_id"] = request_id
    return out
