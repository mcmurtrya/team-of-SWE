import { useState } from "react";
import { apiUrl, getApiKey } from "../lib/api";
import type { ThreadSummary } from "../types/chat";

type Props = {
  threads: ThreadSummary[];
  currentId: string | null;
  onSelect: (id: string) => void;
  onRenamed: () => void;
  onDeleted: (id: string) => void;
};

export function ThreadsPanel({ threads, currentId, onSelect, onRenamed, onDeleted }: Props) {
  const key = getApiKey();
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editTitle, setEditTitle] = useState("");

  const startRename = (t: ThreadSummary) => {
    setEditingId(t.id);
    setEditTitle(t.title?.trim() || "");
  };

  const saveRename = async (id: string) => {
    if (!key) return;
    const title = editTitle.trim() || "Untitled";
    const r = await fetch(apiUrl(`/api/threads/${encodeURIComponent(id)}`), {
      method: "PATCH",
      headers: { "Content-Type": "application/json", "X-API-Key": key },
      body: JSON.stringify({ title }),
    });
    setEditingId(null);
    if (r.ok) onRenamed();
  };

  const remove = async (id: string) => {
    if (!key) return;
    if (!window.confirm("Delete this thread and all of its messages? This cannot be undone.")) return;
    const r = await fetch(apiUrl(`/api/threads/${encodeURIComponent(id)}`), {
      method: "DELETE",
      headers: { "X-API-Key": key },
    });
    if (r.ok) onDeleted(id);
  };

  return (
    <section className="threads-panel" aria-labelledby="threads-heading">
      <h2 id="threads-heading">Threads</h2>
      <p className="muted small">Recent chats on this device (server-stored).</p>
      <ul className="thread-list">
        {threads.map((t) => (
          <li key={t.id} className={t.id === currentId ? "thread-row thread-row-active" : "thread-row"}>
            {editingId === t.id ? (
              <div className="thread-edit">
                <input
                  className="thread-edit-input"
                  value={editTitle}
                  onChange={(e) => setEditTitle(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter") void saveRename(t.id);
                    if (e.key === "Escape") setEditingId(null);
                  }}
                  aria-label="Thread title"
                />
                <button type="button" className="btn btn-small" onClick={() => void saveRename(t.id)}>
                  Save
                </button>
                <button type="button" className="btn btn-small" onClick={() => setEditingId(null)}>
                  Cancel
                </button>
              </div>
            ) : (
              <>
                <button
                  type="button"
                  className="thread-select"
                  onClick={() => onSelect(t.id)}
                  aria-current={t.id === currentId ? "true" : undefined}
                >
                  <span className="thread-title">{t.title?.trim() || "Untitled"}</span>
                  <span className="thread-id muted small">{t.id.slice(0, 8)}…</span>
                </button>
                <div className="thread-actions">
                  <button type="button" className="btn btn-small" onClick={() => startRename(t)} aria-label={`Rename thread ${t.id.slice(0, 8)}`}>
                    Rename
                  </button>
                  <button type="button" className="btn btn-small" onClick={() => void remove(t.id)} aria-label={`Delete thread ${t.id.slice(0, 8)}`}>
                    Delete
                  </button>
                </div>
              </>
            )}
          </li>
        ))}
      </ul>
      {threads.length === 0 && <p className="muted small">No threads yet — send a message to create one.</p>}
    </section>
  );
}
