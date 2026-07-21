export default function MetricCard({ icon: Icon, label, value, delta, deltaGood }) {
  const hasDelta = delta !== undefined && delta !== null;
  const deltaColor = hasDelta
    ? deltaGood
      ? "var(--color-safe)"
      : "var(--color-danger)"
    : "var(--color-muted)";

  return (
    <div
      className="rounded-xl border p-4 flex flex-col gap-2"
      style={{ borderColor: "var(--color-border)", background: "var(--color-surface)" }}
    >
      <div className="flex items-center gap-2" style={{ color: "var(--color-muted)" }}>
        {Icon && <Icon size={15} />}
        <span className="text-xs uppercase tracking-wide">{label}</span>
      </div>
      <div className="flex items-baseline gap-2">
        <span className="text-xl font-semibold" style={{ fontFamily: "var(--font-mono)" }}>
          {value}
        </span>
        {hasDelta && (
          <span className="text-xs font-medium" style={{ fontFamily: "var(--font-mono)", color: deltaColor }}>
            {delta}
          </span>
        )}
      </div>
    </div>
  );
}
