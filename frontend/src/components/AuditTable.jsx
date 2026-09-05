import { useState } from "react";
import { CHANNEL_META, SEGMENT_LABELS } from "../constants";

export default function AuditTable({ auditLog }) {
  const [open, setOpen] = useState(false);

  return (
    <div className="bg-[var(--color-panel)] border border-[var(--color-border)] rounded-md">
      <button
        onClick={() => setOpen((o) => !o)}
        className="w-full flex items-center justify-between px-4 py-3 text-sm font-medium"
      >
        <span>Full audit log ({auditLog.length})</span>
        <span className="text-[var(--color-muted)]">{open ? "hide" : "show"}</span>
      </button>

      {open && (
        <div className="overflow-x-auto border-t border-[var(--color-border)]">
          <table className="w-full text-sm">
            <thead>
              <tr className="text-left text-[var(--color-muted)] text-xs">
                <th className="px-4 py-2 font-normal">case</th>
                <th className="px-4 py-2 font-normal">segment</th>
                <th className="px-4 py-2 font-normal">channel</th>
                <th className="px-4 py-2 font-normal">message</th>
                <th className="px-4 py-2 font-normal">outcome</th>
                <th className="px-4 py-2 font-normal">link</th>
              </tr>
            </thead>
            <tbody>
              {auditLog.map((entry) => (
                <tr key={entry.case_id + entry.timestamp} className="border-t border-[var(--color-border)]">
                  <td className="px-4 py-2 font-mono text-[var(--color-muted)]">{entry.case_id}</td>
                  <td className="px-4 py-2 text-[var(--color-muted)]">
                    {SEGMENT_LABELS[entry.segment] || entry.segment || "—"}
                  </td>
                  <td className="px-4 py-2" style={{ color: CHANNEL_META[entry.channel]?.color }}>
                    {CHANNEL_META[entry.channel]?.label || "—"}
                  </td>
                  <td className="px-4 py-2 text-[var(--color-muted)] max-w-xs truncate">
                    {entry.compliance_approved ? entry.message_preview : entry.compliance_reason}
                  </td>
                  <td className="px-4 py-2">
                    {!entry.compliance_approved
                      ? "blocked"
                      : entry.outcome_recovered
                      ? <span className="text-[var(--color-recovered)]">recovered</span>
                      : "not recovered"}
                  </td>
                  <td className="px-4 py-2">
                    {entry.payment_link && entry.payment_link !== "[PAYMENT_LINK]" ? (
                      <a
                        href={entry.payment_link}
                        target="_blank"
                        rel="noreferrer"
                        className="text-[var(--color-email)] hover:underline"
                      >
                        open
                      </a>
                    ) : (
                      <span className="text-[var(--color-muted)]">—</span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
