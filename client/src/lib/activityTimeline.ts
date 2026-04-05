import type { CollapsedActivityItem, ToolStep } from "../types/chat";

/** Collapse raw SSE steps into grouped delegation rows and tool runs (with file hints). */
export function collapseToolSteps(steps: ToolStep[]): CollapsedActivityItem[] {
  const out: CollapsedActivityItem[] = [];
  let i = 0;
  while (i < steps.length) {
    const s = steps[i];

    if (s.kind === "delegation_start") {
      let j = i + 1;
      let end: Extract<ToolStep, { kind: "delegation_end" }> | undefined;
      while (j < steps.length) {
        const x = steps[j];
        if (x.kind === "delegation_end") {
          end = x;
          break;
        }
        j++;
      }
      if (end) {
        out.push({
          kind: "delegation",
          mode: s.mode,
          depth: s.depth,
          delegationId: s.delegation_id,
          cursorRole: "cursor_role" in s ? (s as { cursor_role?: string }).cursor_role : undefined,
          status: end.status,
          detail: end.detail,
        });
        i = j + 1;
        continue;
      }
      i++;
      continue;
    }

    if (s.kind === "tool_start") {
      const name = s.name ?? "?";
      const files: string[] = [];
      let j = i + 1;
      let endIdx = -1;
      while (j < steps.length) {
        const x = steps[j];
        if (x.kind === "file_written" && x.path) {
          files.push(x.path);
        }
        if (x.kind === "tool_end" && (x.name === name || !x.name)) {
          endIdx = j;
          break;
        }
        j++;
      }
      if (endIdx >= 0) {
        out.push({ kind: "tool", name, files });
        i = endIdx + 1;
        continue;
      }
      i++;
      continue;
    }

    if (s.kind === "file_written") {
      out.push({ kind: "file_only", path: s.path });
      i++;
      continue;
    }

    if (s.kind === "tool_end" || s.kind === "delegation_end") {
      i++;
      continue;
    }

    i++;
  }
  return out;
}
