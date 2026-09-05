import { CHANNEL_META, SEGMENT_LABELS } from "../constants";

function CaseRow({ entry }) {
  const blocked = !entry.compliance_approved;
  const recovered = entry.outcome_recovered;

  return (
    <div className="flex items-center gap-3 py-2 px-3 border-b border-[var(--color-border)] last:border-0 text-sm">
      <span className="font-mono text-[var(--color-muted)] w-20 shrink-0">{entry.case_id}</span>

      <span className="text-[var(--color-muted)] w-36 shrink-0 truncate">
        {SEGMENT_LABELS[entry.segment] || entry.segment || "—"}
      </span>

      {blocked ? (
        <span className="text-[var(--color-muted)] italic">blocked — {entry.compliance_reason}</span>
      ) : (
        <>
          <span
            className="flex items-center gap-1.5 w-16 shrink-0"
            style={{ color: CHANNEL_META[entry.channel]?.color }}
          >
            <span
              className="inline-block w-1.5 h-1.5 rounded-full"
              style={{ backgroundColor: CHANNEL_META[entry.channel]?.color }}
            />
            {CHANNEL_META[entry.channel]?.label}
          </span>

          <span className={recovered ? "text-[var(--color-recovered)]" : "text-[var(--color-muted)]"}>
            {recovered ? "✓ recovered" : "not recovered"}
          </span>

          {recovered && (
            <span className="font-mono text-[var(--color-recovered)] ml-auto">
              ₹{entry.amount_recovered.toLocaleString("en-IN")}
            </span>
          )}
        </>
      )}
    </div>
  );
}

export default function CaseFeed({ auditLog }) {
  const recent = [...auditLog].reverse().slice(0, 30);

  return (
    <div className="bg-[var(--color-panel)] border border-[var(--color-border)] rounded-md flex flex-col">
      <div className="px-4 py-3 border-b border-[var(--color-border)]">
        <h2 className="text-sm font-medium">Live case feed</h2>
      </div>
      <div className="overflow-y-auto max-h-[280px]">
        {recent.length === 0 ? (
          <div className="px-4 py-8 text-center text-sm text-[var(--color-muted)]">
            No cases processed yet.
          </div>
        ) : (
          recent.map((entry) => <CaseRow key={entry.case_id + entry.timestamp} entry={entry} />)
        )}
      </div>
    </div>
  );
}
