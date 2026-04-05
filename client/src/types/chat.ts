export type ChatMessage = {
  id: string;
  role: "user" | "assistant";
  content: string;
  status?: "streaming" | "done" | "error";
};

export type ToolStep =
  | { kind: "tool_start"; name?: string }
  | { kind: "tool_end"; name?: string }
  | { kind: "file_written"; path?: string }
  | { kind: "delegation_start"; delegation_id?: string; depth?: number; mode?: string }
  | { kind: "delegation_end"; delegation_id?: string; status?: string; detail?: string | null };

/** One row in the Activity panel after collapsing start/end pairs. */
export type CollapsedActivityItem =
  | {
      kind: "delegation";
      mode?: string;
      depth?: number;
      delegationId?: string;
      status?: string;
      detail?: string | null;
    }
  | { kind: "tool"; name: string; files: string[] }
  | { kind: "file_only"; path?: string };

export type ThreadSummary = {
  id: string;
  title: string | null;
  created_at: string | null;
  updated_at: string | null;
};
