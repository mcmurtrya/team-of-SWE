import { useCallback, useEffect, useState } from "react";
import { apiUrl, getApiKey } from "../lib/api";

type Entry = { path: string; kind: "file" | "dir" };

type Props = {
  refreshToken: number;
};

export function FilesPanel({ refreshToken }: Props) {
  const [entries, setEntries] = useState<Entry[]>([]);
  const [selected, setSelected] = useState<string | null>(null);
  const [content, setContent] = useState<string>("");
  const [error, setError] = useState<string>("");
  const [loading, setLoading] = useState(false);

  const key = getApiKey();

  const loadTree = useCallback(async () => {
    if (!key) {
      setError("Set VITE_API_KEY in .env (see .env.example).");
      return;
    }
    setLoading(true);
    setError("");
    try {
      const r = await fetch(apiUrl("/api/workspace/tree"), {
        headers: { "X-API-Key": key },
        cache: "no-store",
      });
      const data = (await r.json()) as { entries?: Entry[]; detail?: string };
      if (!r.ok) {
        setError(typeof data.detail === "string" ? data.detail : r.statusText);
        return;
      }
      setEntries(data.entries ?? []);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setLoading(false);
    }
  }, [key]);

  useEffect(() => {
    void loadTree();
  }, [loadTree, refreshToken]);

  const loadFile = async (path: string) => {
    if (!key) return;
    setSelected(path);
    setContent("");
    setError("");
    try {
      const qs = new URLSearchParams({ path });
      const r = await fetch(apiUrl(`/api/workspace/file?${qs}`), {
        headers: { "X-API-Key": key },
        cache: "no-store",
      });
      const data = (await r.json()) as { content?: string; detail?: string };
      if (!r.ok) {
        setError(typeof data.detail === "string" ? data.detail : r.statusText);
        return;
      }
      setContent(data.content ?? "");
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    }
  };

  const files = entries.filter((e) => e.kind === "file").sort((a, b) => a.path.localeCompare(b.path));

  return (
    <section className="files-panel" aria-labelledby="files-heading">
      <div className="files-panel-head">
        <h2 id="files-heading">Workspace files</h2>
        <button type="button" className="btn btn-small" onClick={() => void loadTree()} disabled={loading}>
          Refresh
        </button>
      </div>
      {error && <p className="err-text">{error}</p>}
      <ul className="file-list">
        {files.map((f) => (
          <li key={f.path}>
            <button
              type="button"
              className={`file-link ${selected === f.path ? "active" : ""}`}
              onClick={() => void loadFile(f.path)}
            >
              {f.path}
            </button>
          </li>
        ))}
      </ul>
      {selected && (
        <div className="file-preview">
          <h3 className="file-preview-title">{selected}</h3>
          <pre className="file-preview-body">{content}</pre>
        </div>
      )}
    </section>
  );
}
