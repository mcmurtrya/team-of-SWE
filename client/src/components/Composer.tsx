type Props = {
  value: string;
  onChange: (v: string) => void;
  onSend: () => void;
  onStop: () => void;
  busy: boolean;
  canSend: boolean;
};

export function Composer({ value, onChange, onSend, onStop, busy, canSend }: Props) {
  return (
    <div className="composer">
      <label className="sr-only" htmlFor="composer-input">
        Message
      </label>
      <textarea
        id="composer-input"
        className="composer-input"
        rows={3}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        onKeyDown={(e) => {
          if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            if (!busy && canSend) onSend();
          }
        }}
        placeholder="Write a message… (Shift+Enter for new line)"
        disabled={busy}
      />
      <div className="composer-actions">
        {busy ? (
          <button type="button" className="btn btn-stop" onClick={onStop} aria-label="Stop generating">
            Stop
          </button>
        ) : (
          <button type="button" className="btn btn-send" onClick={onSend} disabled={!canSend} aria-label="Send message">
            Send
          </button>
        )}
      </div>
    </div>
  );
}
