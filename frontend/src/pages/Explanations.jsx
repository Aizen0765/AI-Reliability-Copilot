import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { fetchComparisons } from "../lib/api";
import { riskOf } from "../lib/risk";
import { recentComparisons as mockComparisons } from "../lib/mockData";

export default function Explanations() {
  const [comparisons, setComparisons] = useState([]);
  const [usingMock, setUsingMock] = useState(false);
  const [expanded, setExpanded] = useState(null);

  useEffect(() => {
    fetchComparisons()
      .then((data) => setComparisons(data))
      .catch(() => {
        setComparisons(mockComparisons);
        setUsingMock(true);
      });
  }, []);

  return (
    <div className="flex flex-col gap-4">
      {usingMock && (
        <p className="text-xs" style={{ color: "var(--color-warning)" }}>
          Backend GET /api/comparisons isn't available yet — showing mock history for now.
        </p>
      )}

      <div
        className="rounded-xl border"
        style={{ borderColor: "var(--color-border)", background: "var(--color-surface)" }}
      >
        <p className="text-xs uppercase tracking-wide px-4 pt-4 pb-2" style={{ color: "var(--color-muted)" }}>
          Past explanations
        </p>
        <ul>
          {comparisons.map((c) => {
            const risk = riskOf(c.risk_level);
            const isOpen = expanded === c.comparison_id;
            return (
              <li key={c.comparison_id} className="border-t" style={{ borderColor: "var(--color-border)" }}>
                <button
                  onClick={() => setExpanded(isOpen ? null : c.comparison_id)}
                  className="w-full flex items-center gap-3 px-4 py-3 text-left"
                >
                  <span className="w-2 h-2 rounded-full shrink-0" style={{ background: risk.color }} />
                  <span className="flex-1">
                    <span className="text-sm" style={{ fontFamily: "var(--font-mono)" }}>
                      {c.version_a} to {c.version_b}
                    </span>
                    <span className="block text-xs mt-0.5" style={{ color: "var(--color-muted)" }}>
                      {c.regression_detected ? "Regression detected" : "No regression"} - {Math.round(c.confidence_score * 100)}% confidence
                    </span>
                  </span>
                </button>
                {isOpen && (
                  <div className="px-4 pb-4">
                    {c.human_readable_report ? (
                      <pre
                        className="text-xs whitespace-pre-wrap rounded-lg p-3"
                        style={{ background: "var(--color-surface-raised)", fontFamily: "var(--font-mono)", color: "var(--color-text)" }}
                      >
                        {c.human_readable_report}
                      </pre>
                    ) : (
                      <p className="text-xs" style={{ color: "var(--color-muted)" }}>
                        No stored explanation for this comparison.{" "}
                        <Link
                          to={`/comparisons?a=${encodeURIComponent(c.version_a_run_id || "")}&b=${encodeURIComponent(c.version_b_run_id || "")}`}
                          style={{ color: "var(--color-accent)" }}
                        >
                          Re-run it on the Comparisons page
                        </Link>
                      </p>
                    )}
                  </div>
                )}
              </li>
            );
          })}
          {comparisons.length === 0 && (
            <li className="px-4 py-3 text-sm" style={{ color: "var(--color-muted)" }}>
              No comparisons yet.
            </li>
          )}
        </ul>
      </div>
    </div>
  );
}
