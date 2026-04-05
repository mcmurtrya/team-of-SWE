import type { ChatMessage } from "../types/chat";
import { mapSseErrorDetail } from "./streamErrors";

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
    if (m.role === "assistant") {
      const raw = m.content.trim();
      if (raw === "Error: model hit max_tokens" || raw === "model hit max_tokens") {
        const { key, message } = mapSseErrorDetail("model hit max_tokens");
        return {
          id: m.id,
          role: "assistant" as const,
          content: message,
          status: "error",
          errorKey: key,
        };
      }
      if (raw === "Error: max tool calls exceeded" || raw === "max tool calls exceeded") {
        const { key, message } = mapSseErrorDetail("max tool calls exceeded");
        return {
          id: m.id,
          role: "assistant" as const,
          content: message,
          status: "error",
          errorKey: key,
        };
      }
    }
    return { id: m.id, role: "assistant" as const, content: m.content, status: "done" as const };
  });
}
