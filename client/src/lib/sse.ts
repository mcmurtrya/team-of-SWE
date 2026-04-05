export type StreamPayload =
  | { type: "meta"; thread_id: string; protocol_version?: number }
  | { type: "token"; text: string }
  | { type: "done" }
  | { type: "error"; detail: string; request_id?: string }
  | { type: "tool_start"; name?: string }
  | { type: "tool_end"; name?: string }
  | { type: "file_written"; path?: string }
  | {
      type: "delegation_start";
      delegation_id: string;
      thread_id: string;
      depth: number;
      mode?: string;
      cursor_role?: string;
    }
  | {
      type: "delegation_end";
      delegation_id: string;
      thread_id: string;
      status: "ok" | "error";
      detail?: string | null;
    }
  | Record<string, unknown>;

export function parseSseChunk(buffer: string): { events: StreamPayload[]; rest: string } {
  const events: StreamPayload[] = [];
  let rest = buffer;
  let sep: number;
  while ((sep = rest.indexOf("\n\n")) !== -1) {
    const block = rest.slice(0, sep);
    rest = rest.slice(sep + 2);
    for (const line of block.split("\n")) {
      if (!line.startsWith("data:")) continue;
      const raw = line.slice(5).trim();
      if (!raw) continue;
      try {
        events.push(JSON.parse(raw) as StreamPayload);
      } catch {
        /* ignore malformed line */
      }
    }
  }
  return { events, rest };
}
