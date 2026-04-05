import type { ChatMessage } from "../types/chat";

/** Map API message rows to chat bubbles (same rules as hydration in App). */
export function mapApiMessagesToChat(
  rows: Array<{ id: string; role: string; content: string; tool_name?: string | null }>,
): ChatMessage[] {
  return rows.map((m) => {
    if (m.role === "user") {
      return { id: m.id, role: "user" as const, content: m.content, status: "done" as const };
    }
    if (m.role === "tool") {
      const label = m.tool_name ? `Tool result (${m.tool_name})` : "Tool result";
      return { id: m.id, role: "assistant" as const, content: `${label}\n${m.content}`, status: "done" as const };
    }
    if (m.role === "assistant" && !m.content.trim() && m.tool_name) {
      return {
        id: m.id,
        role: "assistant" as const,
        content: `Calling tool: ${m.tool_name}`,
        status: "done" as const,
      };
    }
    return { id: m.id, role: "assistant" as const, content: m.content, status: "done" as const };
  });
}
