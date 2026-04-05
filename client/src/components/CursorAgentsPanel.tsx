import { useEffect, useState } from "react";
import { apiUrl, getApiKey } from "../lib/api";

export function CursorAgentsPanel() {
  const key = getApiKey();
  const [prompt, setPrompt] = useState("");
  const [repository, setRepository] = useState("");
  const [ref, setRef] = useState("main");
  const [autoPr, setAutoPr] = useState(false);
  const [result, setResult] = useState("");
  const [busy, setBusy] = useState(false);
  const [cursorEnabled, setCursorEnabled] = useState<boolean | null>(null);

  useEffect(() => {
    if (!key) {
      setCursorEnabled(false);
      return;
    }
    let cancelled = false;
    void fetch(apiUrl("/api/features"), {
      headers: { "X-API-Key": key },
      cache: "no-store",
    })
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(String(r.status)))))
      .then((d: { enable_cursor_tool?: boolean }) => {
        if (!cancelled) setCursorEnabled(!!d.enable_cursor_tool);
      })
      .catch(() => {
        if (!cancelled) setCursorEnabled(false);
      });
    return () => {
      cancelled = true;
    };
  }, [key]);

  const launch = async () => {
    if (!key || !prompt.trim() || cursorEnabled === false) return;
    setBusy(true);
    setResult("");
    try {
      const r = await fetch(apiUrl("/api/cursor/agents"), {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-API-Key": key,
        },
        body: JSON.stringify({
          prompt: prompt.trim(),
          repository: repository.trim() || undefined,
          ref: ref.trim() || "main",
          auto_create_pr: autoPr,
        }),
        cache: "no-store",
      });
      const text = await r.text();
      setResult(text);
    } catch (e) {
      setResult(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  };

  const listAgents = async () => {
    if (!key || cursorEnabled === false) return;
    setBusy(true);
    setResult("");
    try {
      const r = await fetch(apiUrl("/api/cursor/agents"), {
        headers: { "X-API-Key": key },
        cache: "no-store",
      });
      const text = await r.text();
      setResult(text);
    } catch (e) {
      setResult(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  };

  const disabledByFlag = cursorEnabled === false;
  const controlsBusy = busy || cursorEnabled === null;

  return (
    <section className="cursor-panel" aria-labelledby="cursor-heading">
      <h2 id="cursor-heading">Cursor Cloud Agents</h2>
      <p className="muted small">Uses CURSOR_API_KEY on the server. Set CURSOR_DEFAULT_REPOSITORY to omit repo below.</p>
      {cursorEnabled === null && key && <p className="muted small">Checking feature flags…</p>}
      {disabledByFlag && (
        <p className="muted small" role="status">
          Cursor Cloud is disabled (set <code>features.enable_cursor_tool</code> or{" "}
          <code>TEAM_CURSOR_FEATURES__ENABLE_CURSOR_TOOL=true</code> and restart the API).
        </p>
      )}
      <label className="field">
        <span>Prompt</span>
        <textarea
          rows={3}
          value={prompt}
          onChange={(e) => setPrompt(e.target.value)}
          disabled={controlsBusy || disabledByFlag}
        />
      </label>
      <label className="field">
        <span>Repository URL (optional)</span>
        <input
          value={repository}
          onChange={(e) => setRepository(e.target.value)}
          disabled={controlsBusy || disabledByFlag}
          placeholder="https://github.com/org/repo"
        />
      </label>
      <label className="field row-inline">
        <span>Ref</span>
        <input value={ref} onChange={(e) => setRef(e.target.value)} disabled={controlsBusy || disabledByFlag} />
        <label className="row-inline">
          <input
            type="checkbox"
            checked={autoPr}
            onChange={(e) => setAutoPr(e.target.checked)}
            disabled={controlsBusy || disabledByFlag}
          />
          Auto PR
        </label>
      </label>
      <div className="row">
        <button
          type="button"
          className="btn btn-send"
          onClick={() => void launch()}
          disabled={controlsBusy || disabledByFlag || !prompt.trim()}
        >
          Launch agent
        </button>
        <button type="button" className="btn btn-small" onClick={() => void listAgents()} disabled={controlsBusy || disabledByFlag}>
          List agents
        </button>
      </div>
      {result && (
        <pre className="cursor-result" role="status">
          {result}
        </pre>
      )}
    </section>
  );
}
