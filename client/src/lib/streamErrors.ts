import type { AssistantErrorKey } from "../types/chat";

export function mapSseErrorDetail(detail: string): { key: AssistantErrorKey; message: string } {
  const d = detail.trim();
  if (d === "model hit max_tokens") {
    return {
      key: "max_tokens",
      message:
        "The model stopped because this reply reached the maximum length for one turn. Ask for a shorter answer, or split the work into smaller steps.",
    };
  }
  if (d === "max tool calls exceeded") {
    return {
      key: "max_tool_calls",
      message:
        "The model stopped because it hit the maximum number of tool calls allowed for this turn. Narrow your request or try again.",
    };
  }
  return { key: "generic", message: `Something went wrong: ${detail}` };
}
