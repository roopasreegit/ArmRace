import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import { CHANNEL_META, SEGMENT_LABELS } from "../constants";

function toChartData(banditState) {
  return Object.entries(banditState).map(([segment, channels]) => ({
    segment: SEGMENT_LABELS[segment] || segment,
    email: channels.email?.mean_estimate ?? 0,
    sms: channels.sms?.mean_estimate ?? 0,
    voice: channels.voice?.mean_estimate ?? 0,
  }));
}

function CustomTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  return (
    <div className="bg-[var(--color-panel)] border border-[var(--color-border)] rounded-md px-3 py-2 text-xs">
      <div className="text-[var(--color-muted)] mb-1">{label}</div>
      {payload.map((p) => (
        <div key={p.dataKey} style={{ color: p.fill }} className="font-mono">
          {CHANNEL_META[p.dataKey].label}: {Math.round(p.value * 100)}%
        </div>
      ))}
    </div>
  );
}

export default function BanditChart({ banditState }) {
  const hasData = banditState && Object.keys(banditState).length > 0;
  const data = hasData ? toChartData(banditState) : [];

  return (
    <div className="bg-[var(--color-panel)] border border-[var(--color-border)] rounded-md p-5">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-sm font-medium">Channel allocation by segment</h2>
        <div className="flex items-center gap-3 text-xs text-[var(--color-muted)]">
          {Object.entries(CHANNEL_META).map(([key, meta]) => (
            <span key={key} className="flex items-center gap-1.5">
              <span
                className="inline-block w-2 h-2 rounded-full"
                style={{ backgroundColor: meta.color }}
              />
              {meta.label}
            </span>
          ))}
        </div>
      </div>

      {!hasData ? (
        <div className="h-64 flex items-center justify-center text-sm text-[var(--color-muted)]">
          Run a batch to see the bandit learn in real time.
        </div>
      ) : (
        <ResponsiveContainer width="100%" height={280}>
          <BarChart data={data} margin={{ top: 4, right: 8, left: -16, bottom: 4 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border)" vertical={false} />
            <XAxis
              dataKey="segment"
              tick={{ fill: "var(--color-muted)", fontSize: 11 }}
              tickLine={false}
              axisLine={{ stroke: "var(--color-border)" }}
            />
            <YAxis
              tickFormatter={(v) => `${Math.round(v * 100)}%`}
              domain={[0, 1]}
              tick={{ fill: "var(--color-muted)", fontSize: 11 }}
              tickLine={false}
              axisLine={{ stroke: "var(--color-border)" }}
            />
            <Tooltip content={<CustomTooltip />} cursor={{ fill: "var(--color-border)", opacity: 0.3 }} />
            <Bar dataKey="email" fill={CHANNEL_META.email.color} radius={[2, 2, 0, 0]} />
            <Bar dataKey="sms" fill={CHANNEL_META.sms.color} radius={[2, 2, 0, 0]} />
            <Bar dataKey="voice" fill={CHANNEL_META.voice.color} radius={[2, 2, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      )}
    </div>
  );
}
