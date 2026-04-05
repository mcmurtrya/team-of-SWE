import { useCallback, useEffect, useRef, useState } from "react";
import { Composer } from "./components/Composer";
import { CursorAgentsPanel } from "./components/CursorAgentsPanel";
import { FilesPanel } from "./components/FilesPanel";
import { MessageList } from "./components/MessageList";
import { ThreadsPanel } from "./components/ThreadsPanel";
import { apiUrl, getApiKey } from "./lib/api";
import { mapApiMessagesToChat } from "./lib/mapMessages";
import { parseSseChunk, type StreamPayload } from "./lib/sse";
import type { ChatMessage, ThreadSummary, ToolStep } from "./types/chat";

const THREAD_STORAGE_KEY = "team_cursor_thread_id";

export function App() {
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [toolSteps, setToolSteps] = useState<ToolStep[]>([]);
  const [busy, setBusy] = useState(false);
  const [fileRefresh, setFileRefresh] = useState(0);
  const [threads, setThreads] = useState<ThreadSummary[]>([]);
  const [threadId, setThreadId] = useState<string | null>(() => sessionStorage.getItem(THREAD_STORAGE_KEY));
  const abortRef = useRef<AbortController | null>(null);
  const hydratedRef = useRef(false);

  const loadThreads = useCallback(async () => {
    const apiKey = getApiKey();
    if (!apiKey) return;
    try {
      const r = await fetch(apiUrl("/api/threads?limit=50"), {
        headers: { "X-API-Key": apiKey },
        cache: "no-store",
      });
      if (!r.ok) return;
      const data = (await r.json()) as { threads?: ThreadSummary[] };
      setThreads(data.threads ?? []);
    } catch {
      /* ignore list errors */
    }
  }, []);

  const loadMessagesForThread = useCallback(async (id: string) => {
    const apiKey = getApiKey();
    if (!apiKey) return;
    const r = await fetch(apiUrl(`/api/threads/${encodeURIComponent(id)}/messages`), {
      headers: { "X-API-Key": apiKey },
      cache: "no-store",
    });
    if (!r.ok) {
      sessionStorage.removeItem(THREAD_STORAGE_KEY);
      setThreadId(null);
      setMessages([]);
      return;
    }
    const data = (await r.json()) as {
      messages?: Array<{ id: string; role: string; content: string; tool_name?: string | null }>;
    };
    setMessages(mapApiMessagesToChat(data.messages ?? []));
    setThreadId(id);
    sessionStorage.setItem(THREAD_STORAGE_KEY, id);
  }, []);

  useEffect(() => {
    void loadThreads();
  }, [loadThreads]);

  useEffect(() => {
    const apiKey = getApiKey();
    const saved = sessionStorage.getItem(THREAD_STORAGE_KEY);
    if (!apiKey || !saved || hydratedRef.current) return;
    hydratedRef.current = true;
    void (async () => {
      try {
        await loadMessagesForThread(saved);
      } catch {
        sessionStorage.removeItem(THREAD_STORAGE_KEY);
        setThreadId(null);
      }
    })();
  }, [loadMessagesForThread]);

  const newChat = useCallback(() => {
    sessionStorage.removeItem(THREAD_STORAGE_KEY);
    setThreadId(null);
    setMessages([]);
    setToolSteps([]);
    hydratedRef.current = true;
  }, []);

  const openThread = useCallback(
    async (id: string) => {
      setToolSteps([]);
      hydratedRef.current = true;
      await loadMessagesForThread(id);
    },
    [loadMessagesForThread],
  );

  const handleThreadDeleted = useCallback(
    (id: string) => {
      void loadThreads();
      if (threadId === id) {
        newChat();
      }
    },
    [loadThreads, newChat, threadId],
  );

  const stop = useCallback(() => {
    abortRef.current?.abort();
  }, []);

  const send = useCallback(async () => {
    const message = input.trim();
    if (!message || busy) return;
    const apiKey = getApiKey();
    if (!apiKey) {
      setMessages((prev) => [
        ...prev,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          content:
            "The client API key is missing. Add VITE_API_KEY to the repo root .env (same value as API_KEY), restart Vite, and reload this page.",
          status: "error",
        },
      ]);
      return;
    }

    const userId = crypto.randomUUID();
    const assistantId = crypto.randomUUID();
    setMessages((prev) => [
      ...prev,
      { id: userId, role: "user", content: message },
      { id: assistantId, role: "assistant", content: "", status: "streaming" },
    ]);
    setToolSteps([]);
    setInput("");
    setBusy(true);

    abortRef.current?.abort();
    const ac = new AbortController();
    abortRef.current = ac;

    const chatUrl = apiUrl("/api/chat");

    let buffer = "";

    const applyEvents = (events: StreamPayload[]) => {
      for (const ev of events) {
        if (!ev || typeof ev !== "object" || !("type" in ev)) continue;
        const t = (ev as { type: string }).type;
        if (t === "meta" && "thread_id" in ev) {
          const tid = String((ev as { thread_id: string }).thread_id);
          setThreadId(tid);
          sessionStorage.setItem(THREAD_STORAGE_KEY, tid);
          void loadThreads();
          continue;
        }
        if (t === "error" && "detail" in ev) {
          setMessages((prev) =>
            prev.map((m) =>
              m.id === assistantId
                ? { ...m, content: `Error: ${String((ev as { detail: unknown }).detail)}`, status: "error" }
                : m,
            ),
          );
          continue;
        }
        if (t === "token" && "text" in ev) {
          const piece = String((ev as { text: string }).text);
          setMessages((prev) =>
            prev.map((m) => (m.id === assistantId ? { ...m, content: m.content + piece } : m)),
          );
        }
        if (t === "delegation_start") {
          const d = ev as {
            delegation_id?: string;
            depth?: number;
            mode?: string;
          };
          setToolSteps((s) => [
            ...s,
            {
              kind: "delegation_start" as const,
              delegation_id: d.delegation_id,
              depth: d.depth,
              mode: d.mode,
            },
          ]);
        }
        if (t === "delegation_end") {
          const d = ev as {
            delegation_id?: string;
            status?: string;
            detail?: string | null;
          };
          setToolSteps((s) => [
            ...s,
            {
              kind: "delegation_end" as const,
              delegation_id: d.delegation_id,
              status: d.status,
              detail: d.detail,
            },
          ]);
        }
        if (t === "tool_start") {
          setToolSteps((s) => [...s, { kind: "tool_start", name: (ev as { name?: string }).name }]);
        }
        if (t === "tool_end") {
          setToolSteps((s) => [...s, { kind: "tool_end", name: (ev as { name?: string }).name }]);
        }
        if (t === "file_written") {
          setToolSteps((s) => [...s, { kind: "file_written", path: (ev as { path?: string }).path }]);
          setFileRefresh((k) => k + 1);
        }
        if (t === "done") {
          setMessages((prev) =>
            prev.map((m) => (m.id === assistantId ? { ...m, status: "done" } : m)),
          );
        }
      }
    };

    try {
      const res = await fetch(chatUrl, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-API-Key": apiKey,
        },
        body: JSON.stringify({
          message,
          ...(threadId ? { thread_id: threadId } : {}),
        }),
        cache: "no-store",
        signal: ac.signal,
      });

      if (!res.ok || !res.body) {
        const errText = await res.text();
        setMessages((prev) =>
          prev.map((m) =>
            m.id === assistantId ? { ...m, content: `Error ${res.status}: ${errText}`, status: "error" } : m,
          ),
        );
        return;
      }

      const reader = res.body.getReader();
      const decoder = new TextDecoder();

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });
        const parsed = parseSseChunk(buffer);
        buffer = parsed.rest;
        applyEvents(parsed.events);
      }
      buffer += decoder.decode();
      if (buffer.trim()) {
        const parsed = parseSseChunk(buffer.endsWith("\n\n") ? buffer : `${buffer}\n\n`);
        applyEvents(parsed.events);
      }
    } catch (e) {
      if (e instanceof Error && e.name === "AbortError") {
        setMessages((prev) =>
          prev.map((m) => (m.id === assistantId ? { ...m, content: `${m.content}\n…`, status: "done" } : m)),
        );
      } else {
        const msg = e instanceof Error ? e.message : String(e);
        const isNet = /fetch|network|failed to load|load failed/i.test(msg);
        setMessages((prev) =>
          prev.map((m) =>
            m.id === assistantId
              ? {
                  ...m,
                  content: isNet
                    ? `Network error: ${msg}. Is the API running? If the Vite proxy fails, set VITE_API_ORIGIN to your API base URL.`
                    : msg,
                  status: "error",
                }
              : m,
          ),
        );
      }
    } finally {
      setMessages((prev) =>
        prev.map((m) =>
          m.id === assistantId && m.status === "streaming" ? { ...m, status: "done" } : m,
        ),
      );
      setBusy(false);
      abortRef.current = null;
      setFileRefresh((k) => k + 1);
      void loadThreads();
    }
  }, [busy, input, threadId, loadThreads]);

  const hasApiKey = !!getApiKey();

  return (
    <div className="app-shell">
      <a href="#chat-main" className="skip-link">
        Skip to chat
      </a>
      <header className="app-header">
        <div>
          <h1>Team Cursor</h1>
          <p className="muted small">
            Chat · workspace · Cursor Cloud (configure API keys in .env)
            {threadId ? ` · thread ${threadId.slice(0, 8)}…` : ""}
          </p>
        </div>
        <button type="button" className="btn btn-small" onClick={newChat}>
          New chat
        </button>
      </header>

      {!hasApiKey && (
        <p className="err-text app-key-banner" role="alert">
          <strong>API key missing.</strong> Set <code>VITE_API_KEY</code> in the repo root <code>.env</code> (match <code>API_KEY</code> on the server) and restart the dev server.
        </p>
      )}

      <div className="app-grid">
        <aside className="rail rail-left">
          <ThreadsPanel
            threads={threads}
            currentId={threadId}
            onSelect={(id) => void openThread(id)}
            onRenamed={() => void loadThreads()}
            onDeleted={handleThreadDeleted}
          />
          <FilesPanel refreshToken={fileRefresh} />
        </aside>

        <main id="chat-main" className="chat-main" tabIndex={-1} aria-label="Chat conversation">
          <MessageList
            messages={messages}
            toolSteps={toolSteps}
            emptyHint={
              hasApiKey
                ? undefined
                : "After you add VITE_API_KEY and reload, you can send messages here. Threads are stored in the server database."
            }
          />
          <Composer
            value={input}
            onChange={setInput}
            onSend={send}
            onStop={stop}
            busy={busy}
            canSend={input.trim().length > 0 && hasApiKey}
          />
        </main>

        <aside className="rail rail-right">
          <CursorAgentsPanel />
        </aside>
      </div>
    </div>
  );
}
