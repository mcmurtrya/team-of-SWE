# Chat SSE protocol (`POST /chat`)

Server-sent events for the assistant stream. Each event is one JSON object per `data:` line, separated by a blank line (`\n\n`). Encoding: UTF-8.

**Protocol version:** The first event is always **`meta`**, which includes **`protocol_version`** (integer). Clients should ignore unknown event types and tolerate missing optional fields. See [`docs/RELEASE.md`](RELEASE.md) for when to bump the version.

Current **`protocol_version`**: **1** (defined in `src/team_cursor/sse_protocol.py`).

## Event reference

| `type` | Required fields | Description | Produced by |
|--------|-----------------|-------------|-------------|
| `meta` | `thread_id`, `protocol_version` | Starts the stream; identifies the conversation thread. | `app.py` (`meta_event`) |
| `token` | `text` | Assistant text chunk. | `anthropic_loop.py`, stub stream |
| `tool_start` | `name` | Tool invocation begins. | `anthropic_loop.py`, stub |
| `tool_end` | `name` | Tool invocation ends. | `anthropic_loop.py`, stub |
| `file_written` | `path` | Workspace file notification (optional in UI). | `anthropic_loop.py`, stub |
| `delegation_start` | `delegation_id`, `thread_id`, `depth`, `mode`; optional `cursor_role` | Sub-agent / Cursor delegation started. | `anthropic_loop.py` |
| `delegation_end` | `delegation_id`, `thread_id`, `status`; optional `detail` | Delegation finished. | `anthropic_loop.py` |
| `error` | `detail`; optional `request_id` (matches `X-Request-Id` when the client sent it) | Recoverable or fatal error text; correlation for logs. | `anthropic_loop.py` (`error_event`), stub |
| `done` | — | Stream complete; no more events. | `anthropic_loop.py`, stub |

## Consumers

- **Browser:** `client/src/lib/sse.ts` (`parseSseChunk`, `StreamPayload`), `client/src/App.tsx` (handler).
- **Proxy:** `server/src/index.ts` forwards the raw SSE body; does not parse JSON events.

## Correlation

Clients may send **`X-Request-Id`** (UUID) on `POST /chat`. Express forwards it to FastAPI; the server logs `chat_stream_start` with `thread_id` and `request_id` when present. **`error`** events may include the same **`request_id`** so the UI can show it next to a failure. Do not put secrets in this header.
