import { useCallback, useEffect, useRef, useState } from "react";
import { Composer } from "./components/Composer";
import { CursorAgentsPanel } from "./components/CursorAgentsPanel";
import { FilesPanel } from "./components/FilesPanel";
import { MessageList } from "./components/MessageList";
import { ThreadsPanel } from "./components/ThreadsPanel";
import { apiUrl, getApiKey } from "./lib/api";
import { mapApiMessagesToChat } from "./lib/mapMessages";
import { parseSseChunk, type StreamPayload } from "./lib/sse";
import { mapSseErrorDetail } from "./lib/streamErrors";
import {
  getDensity,
  getThemePreference,
  setDensity,
  setThemePreference,
  type Density,
  type ThemePreference,
} from "./lib/uiPreferences";
import type { ChatMessage, ThreadSummary, ToolStep } from "./types/chat";

const THREAD_STORAGE_KEY = "team_cursor_thread_id";

export function App() {
  const [themePref, setThemePref] = useState<ThemePreference>(() => getThemePreference());
  const [densityPref, setDensityPref] = useState<Density>(() => getDensity());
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
            "Add VITE_API_KEY to your .env file (same value as API_KEY on the server). Copy .env.example if needed, then restart the dev server and reload.",
          status: "error",
          errorKey: "generic",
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
          const { key, message } = mapSseErrorDetail(String((ev as { detail: unknown }).detail));
          const rawRid = (ev as { request_id?: unknown }).request_id;
          const requestId =
            typeof rawRid === "string" && rawRid.trim() ? rawRid.trim() : undefined;
          setMessages((prev) =>
            prev.map((m) =>
              m.id === assistantId
                ? { ...m, content: message, status: "error", errorKey: key, requestId }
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
            cursor_role?: string;
          };
          setToolSteps((s) => [
            ...s,
            {
              kind: "delegation_start" as const,
              delegation_id: d.delegation_id,
              depth: d.depth,
              mode: d.mode,
              cursor_role: d.cursor_role,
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

    const chatRequestId = crypto.randomUUID();

    try {
      const res = await fetch(chatUrl, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-API-Key": apiKey,
          "X-Request-Id": chatRequestId,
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
            m.id === assistantId
              ? {
                  ...m,
                  content: `Error ${res.status}: ${errText}`,
                  status: "error",
                  errorKey: "generic",
                  requestId: chatRequestId,
                }
              : m,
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
                  errorKey: "generic",
                  requestId: chatRequestId,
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
            Threaded chat, workspace tools, optional Cursor Cloud agents
            {threadId ? ` · ${threadId.slice(0, 8)}…` : ""}
          </p>
        </div>
        <div className="app-header-actions">
          <label className="ui-control">
            <span className="ui-control-label">Theme</span>
            <select
              className="ui-select"
              value={themePref}
              onChange={(e) => {
                const v = e.target.value as ThemePreference;
                setThemePreference(v);
                setThemePref(v);
              }}
              aria-label="Color theme"
            >
              <option value="system">System</option>
              <option value="light">Light</option>
              <option value="dark">Dark</option>
            </select>
          </label>
          <label className="ui-control">
            <span className="ui-control-label">Density</span>
            <select
              className="ui-select"
              value={densityPref}
              onChange={(e) => {
                const v = e.target.value as Density;
                setDensity(v);
                setDensityPref(v);
              }}
              aria-label="Layout density"
            >
              <option value="comfortable">Comfortable</option>
              <option value="compact">Compact</option>
            </select>
          </label>
          <button type="button" className="btn btn-small" onClick={newChat}>
            New chat
          </button>
        </div>
      </header>

      {!hasApiKey && (
        <p className="err-text app-key-banner" role="alert">
          <strong>API key required.</strong> Copy <code>.env.example</code> to <code>.env</code>, set <code>VITE_API_KEY</code> to the same value as the server&apos;s <code>API_KEY</code>, then restart the dev server.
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
                : "Configure VITE_API_KEY in .env, reload, then send messages here. Threads are stored on the server."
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
