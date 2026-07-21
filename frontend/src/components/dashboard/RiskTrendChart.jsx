import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import { riskOf } from "../../lib/risk";

function Dot({ cx, cy, payload }) {
  const risk = riskOf(payload.risk_level);
  return <circle cx={cx} cy={cy} r={4} fill={risk.color} stroke="var(--color-surface)" strokeWidth={2} />;
}

function CustomTooltip({ active, payload }) {
  if (!active || !payload || !payload.length) return null;
  const p = payload[0].payload;
  const risk = riskOf(p.risk_level);
  return (
    <div
      className="rounded-lg border px-3 py-2 text-xs"
      style={{ background: "var(--color-surface-raised)", borderColor: "var(--color-border)" }}
    >
      <p style={{ fontFamily: "var(--font-mono)", color: "var(--color-text)" }}>{p.label}</p>
      <p style={{ color: risk.color }}>{p.confidence}% confidence · {risk.label}</p>
    </div>
  );
}

export default function RiskTrendChart({ data }) {
  return (
    <div
      className="rounded-xl border p-4"
      style={{ borderColor: "var(--color-border)", background: "var(--color-surface)" }}
    >
      <p className="text-xs uppercase tracking-wide mb-3" style={{ color: "var(--color-muted)" }}>
        Confidence trend
      </p>
      <ResponsiveContainer width="100%" height={220}>
        <LineChart data={data} margin={{ top: 5, right: 10, left: -20, bottom: 0 }}>
          <CartesianGrid stroke="var(--color-border)" strokeDasharray="3 3" vertical={false} />
          <XAxis
            dataKey="label"
            tick={{ fill: "var(--color-muted)", fontSize: 11 }}
            axisLine={{ stroke: "var(--color-border)" }}
            tickLine={false}
          />
          <YAxis
            domain={[0, 100]}
            tick={{ fill: "var(--color-muted)", fontSize: 11 }}
            axisLine={false}
            tickLine={false}
          />
          <Tooltip content={<CustomTooltip />} />
          <Line
            type="monotone"
            dataKey="confidence"
            stroke="var(--color-accent)"
            strokeWidth={2}
            dot={<Dot />}
            activeDot={{ r: 6 }}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
