import { ShieldCheck, ShieldAlert, ShieldX } from "lucide-react";
import { riskOf } from "../../lib/risk";

const ICONS = { low: ShieldCheck, medium: ShieldAlert, high: ShieldX };

export default function DeployGateHero({ comparison }) {
  const risk = riskOf(comparison.risk_level);
  const Icon = ICONS[comparison.risk_level] ?? ShieldAlert;

  return (
    <section
      className="rounded-2xl border p-6 flex items-center gap-6"
      style={{ borderColor: "var(--color-border)", background: "var(--color-surface)" }}
    >
      <div
        className="w-16 h-16 rounded-full flex items-center justify-center"
        style={{ background: risk.color + "22", boxShadow: `0 0 24px 4px ${risk.color}55` }}
      >
        <Icon size={30} style={{ color: risk.color }} />
      </div>

      <div className="flex-1">
        <p className="text-xs uppercase tracking-widest" style={{ color: "var(--color-muted)" }}>
          Latest comparison · {comparison.comparison_id}
        </p>
        <h1
          className="text-2xl font-semibold mt-1"
          style={{ fontFamily: "var(--font-display)", color: risk.color }}
        >
          {risk.verdict}
        </h1>
        <p className="text-sm mt-1" style={{ color: "var(--color-muted)" }}>
          {comparison.version_a} → {comparison.version_b} ·{" "}
          {comparison.regression_detected ? "Regression detected" : "No regression detected"}
        </p>
      </div>

      <div className="text-right">
        <p className="text-xs" style={{ color: "var(--color-muted)" }}>Confidence</p>
        <p className="text-xl font-medium" style={{ fontFamily: "var(--font-mono)" }}>
          {Math.round(comparison.confidence_score * 100)}%
        </p>
      </div>
    </section>
  );
}
