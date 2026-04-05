import { useMemo } from "react";
import { collapseToolSteps } from "../lib/activityTimeline";
import type { ChatMessage, ToolStep } from "../types/chat";
import { MarkdownMessage } from "./MarkdownMessage";

type Props = {
  messages: ChatMessage[];
  toolSteps: ToolStep[];
  emptyHint?: string;
};

export function MessageList({ messages, toolSteps, emptyHint }: Props) {
  const collapsed = useMemo(() => collapseToolSteps(toolSteps), [toolSteps]);

  return (
    <div className="message-list-wrap">
      <div className="message-list" role="log" aria-live="polite" aria-relevant="additions text">
        {messages.length === 0 && (
          <div className="empty-state" role="status">
            <p className="empty-state-title">Start the conversation</p>
            <p className="muted small empty-hint">
              {emptyHint ??
                "Type a message below and press Send (or Enter). Your thread is saved on the server when the assistant replies."}
            </p>
          </div>
        )}
        {messages.map((m) => (
          <article key={m.id} className={`bubble bubble-${m.role}`} aria-label={m.role === "user" ? "You" : "Assistant"}>
            <div className="bubble-meta">{m.role === "user" ? "You" : "Assistant"}</div>
            {m.role === "assistant" ? (
              <MarkdownMessage content={m.content} />
            ) : (
              <p className="bubble-plain">{m.content}</p>
            )}
            {m.role === "assistant" && m.status === "streaming" && (
              <span className="cursor-pulse" aria-label="Assistant is still responding" />
            )}
            {m.status === "error" && <span className="err-badge">Error</span>}
          </article>
        ))}
      </div>
      {collapsed.length > 0 && (
        <div className="tool-timeline" aria-label="Agent activity">
          <h3 className="tool-timeline-title">Activity</h3>
          <ul className="activity-collapsed-list">
            {collapsed.map((item, i) => (
              <li key={i}>
                {item.kind === "delegation" && (
                  <details className="activity-details" open>
                    <summary>
                      Delegation {item.mode ?? "?"} (depth {item.depth ?? "?"}){" "}
                      {item.status === "ok" ? "✓" : item.status === "error" ? "✗" : ""}
                    </summary>
                    {item.detail && <p className="activity-detail muted small">{item.detail}</p>}
                  </details>
                )}
                {item.kind === "tool" && (
                  <details className="activity-details" open>
                    <summary>
                      Tool: <code>{item.name}</code> ✓
                    </summary>
                    {item.files.length > 0 && (
                      <ul className="activity-files">
                        {item.files.map((p) => (
                          <li key={p}>File: {p}</li>
                        ))}
                      </ul>
                    )}
                  </details>
                )}
                {item.kind === "file_only" && (
                  <p className="activity-file-only muted small">
                    File: <code>{item.path}</code>
                  </p>
                )}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
