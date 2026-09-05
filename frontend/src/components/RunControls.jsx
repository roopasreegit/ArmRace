import { useState } from "react";

const STATUS_STYLES = {
  idle: { label: "idle", color: "var(--color-muted)" },
  running: { label: "running", color: "var(--color-sms)" },
  done: { label: "done", color: "var(--color-recovered)" },
  error: { label: "error", color: "var(--color-voice)" },
};

export default function RunControls({ status, processed, total, onRun, running }) {
  const [limit, setLimit] = useState(30);
  const [maxRealLinks, setMaxRealLinks] = useState(5);

  const s = STATUS_STYLES[status] || STATUS_STYLES.idle;

  return (
    <div className="flex flex-wrap items-center justify-between gap-4 mb-6">
      <div>
        <h1 className="text-xl font-semibold tracking-tight">ArmRace</h1>
        <p className="text-sm text-[var(--color-muted)] mt-0.5">
          Multi-agent subscription payment recovery
        </p>
      </div>

      <div className="flex items-center gap-4">
        <div className="flex items-center gap-2 text-sm">
          <span
            className="inline-block w-2 h-2 rounded-full"
            style={{ backgroundColor: s.color }}
          />
          <span style={{ color: s.color }}>{s.label}</span>
          {status === "running" && (
            <span className="text-[var(--color-muted)] font-mono">
              {processed}/{total}
            </span>
          )}
        </div>

        <label className="flex items-center gap-2 text-sm text-[var(--color-muted)]">
          cases
          <input
            type="number"
            min={1}
            max={150}
            value={limit}
            onChange={(e) => setLimit(Number(e.target.value))}
            className="w-16 bg-[var(--color-panel)] border border-[var(--color-border)] rounded px-2 py-1 font-mono text-[var(--color-text)]"
          />
        </label>

        <label className="flex items-center gap-2 text-sm text-[var(--color-muted)]">
          real links
          <input
            type="number"
            min={0}
            max={20}
            value={maxRealLinks}
            onChange={(e) => setMaxRealLinks(Number(e.target.value))}
            className="w-14 bg-[var(--color-panel)] border border-[var(--color-border)] rounded px-2 py-1 font-mono text-[var(--color-text)]"
          />
        </label>

        <button
          onClick={() => onRun(limit, maxRealLinks)}
          disabled={running}
          className="px-4 py-2 rounded-md bg-[var(--color-recovered)] text-[var(--color-ink)] font-medium text-sm disabled:opacity-40 disabled:cursor-not-allowed"
        >
          {running ? "Running…" : "Run batch"}
        </button>
      </div>
    </div>
  );
}
