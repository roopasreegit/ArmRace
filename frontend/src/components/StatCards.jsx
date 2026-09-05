export default function StatCards({ metrics }) {
  const stats = [
    {
      label: "recovered",
      value: metrics ? `₹${metrics.total_amount_recovered.toLocaleString("en-IN")}` : "₹0",
      accent: "var(--color-recovered)",
    },
    {
      label: "recovery rate",
      value: metrics ? `${Math.round(metrics.recovery_rate * 100)}%` : "0%",
      accent: "var(--color-text)",
    },
    {
      label: "compliance violations",
      value: metrics ? metrics.compliance_violations : 0,
      accent: "var(--color-text)",
    },
    {
      label: "cases contacted",
      value: metrics ? metrics.contacted : 0,
      accent: "var(--color-muted)",
    },
  ];

  return (
    <div className="grid grid-cols-2 md:grid-cols-4 gap-px bg-[var(--color-border)] border border-[var(--color-border)] rounded-md overflow-hidden">
      {stats.map((s) => (
        <div key={s.label} className="bg-[var(--color-panel)] px-5 py-4">
          <div
            className="font-mono text-2xl font-semibold tracking-tight"
            style={{ color: s.accent }}
          >
            {s.value}
          </div>
          <div className="text-sm text-[var(--color-muted)] mt-1">{s.label}</div>
        </div>
      ))}
    </div>
  );
}
