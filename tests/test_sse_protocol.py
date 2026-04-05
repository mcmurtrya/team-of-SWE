"""SSE helper payloads."""

from team_cursor.sse_protocol import error_event, meta_event


def test_meta_event_has_protocol_version() -> None:
    m = meta_event("tid-1")
    assert m["type"] == "meta"
    assert m["thread_id"] == "tid-1"
    assert "protocol_version" in m


def test_error_event_detail_only() -> None:
    e = error_event("oops")
    assert e == {"type": "error", "detail": "oops"}


def test_error_event_includes_request_id() -> None:
    e = error_event("oops", request_id="req-abc")
    assert e == {"type": "error", "detail": "oops", "request_id": "req-abc"}
