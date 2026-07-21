import { ChevronRight } from "lucide-react";
import { riskOf } from "../../lib/risk";

export default function RecentComparisons({ comparisons }) {
  return (
    <div
      className="rounded-xl border"
      style={{ borderColor: "var(--color-border)", background: "var(--color-surface)" }}
    >
      <p
        className="text-xs uppercase tracking-wide px-4 pt-4 pb-2"
        style={{ color: "var(--color-muted)" }}
      >
        Recent comparisons
      </p>
      <ul>
        {comparisons.map((c) => {
          const risk = riskOf(c.risk_level);
          return (
            <li key={c.comparison_id}>
              <button
                className="w-full flex items-center gap-3 px-4 py-3 text-left border-t"
                style={{ borderColor: "var(--color-border)" }}
              >
                <span
                  className="w-2 h-2 rounded-full shrink-0"
                  style={{ background: risk.color }}
                />
                <span className="flex-1 min-w-0">
                  <span className="text-sm" style={{ fontFamily: "var(--font-mono)" }}>
                    {c.version_a} to {c.version_b}
                  </span>
                  <span className="block text-xs mt-0.5" style={{ color: "var(--color-muted)" }}>
                    {c.regression_detected ? "Regression detected" : "No regression"} - {Math.round(c.confidence_score * 100)}% confidence
                  </span>
                </span>
                <ChevronRight size={16} style={{ color: "var(--color-muted)" }} />
              </button>
            </li>
          );
        })}
      </ul>
    </div>
  );
}