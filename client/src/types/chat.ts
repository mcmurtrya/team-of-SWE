import type { components } from "../api/openapi-schema";

/** Known assistant stream errors (SSE); improves copy vs raw server strings. */
export type AssistantErrorKey = "max_tokens" | "max_tool_calls" | "generic";

export type ChatMessage = {
  id: string;
  role: "user" | "assistant";
  content: string;
  status?: "streaming" | "done" | "error";
  /** Set when `status === "error"` for assistant messages from SSE or HTTP. */
  errorKey?: AssistantErrorKey;
  /** Correlation id from SSE `error.request_id` (matches `X-Request-Id` when sent). */
  requestId?: string;
};

export type ToolStep =
  | { kind: "tool_start"; name?: string }
  | { kind: "tool_end"; name?: string }
  | { kind: "file_written"; path?: string }
  | {
      kind: "delegation_start";
      delegation_id?: string;
      depth?: number;
      mode?: string;
      /** Specialist role when using cursor_agent_* tools (e.g. data_engineer). */
      cursor_role?: string;
    }
  | { kind: "delegation_end"; delegation_id?: string; status?: string; detail?: string | null };

/** One row in the Activity panel after collapsing start/end pairs. */
export type CollapsedActivityItem =
  | {
      kind: "delegation";
      mode?: string;
      depth?: number;
      delegationId?: string;
      /** Cursor specialist role id when mode is cursor_cloud from cursor_agent_* tools. */
      cursorRole?: string;
      status?: string;
      detail?: string | null;
    }
  | { kind: "tool"; name: string; files: string[] }
  | { kind: "file_only"; path?: string };

/** Aligned with FastAPI `ThreadSummaryOut` (see `npm run generate:api-types`). */
export type ThreadSummary = components["schemas"]["ThreadSummaryOut"];
