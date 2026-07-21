import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { fetchTraces, compareTraces } from "../lib/api";
import DeployGateHero from "../components/dashboard/DeployGateHero";
import MetricCard from "../components/dashboard/MetricCard";
import { Clock, DollarSign, CheckCircle2 } from "lucide-react";

export default function Comparisons() {
  const [searchParams] = useSearchParams();
  const [traces, setTraces] = useState([]);
  const [traceIdA, setTraceIdA] = useState(searchParams.get("a") || "");
  const [traceIdB, setTraceIdB] = useState(searchParams.get("b") || "");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchTraces()
      .then(setTraces)
      .catch(() => setTraces([]));
  }, []);

  // Auto-run the comparison if both IDs arrived via URL (from the Traces page)
  useEffect(() => {
    const a = searchParams.get("a");
    const b = searchParams.get("b");
    if (a && b) {
      handleCompare(a, b);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function handleCompare(overrideA, overrideB) {
    const a = overrideA || traceIdA;
    const b = overrideB || traceIdB;
    if (!a || !b) {
      setError("Pick both a Version A and Version B run first.");
      return;
    }
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const data = await compareTraces(a, b);
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  const m = result?.structured_metrics?.metrics;

  return (
    <div className="flex flex-col gap-6">
      <div
        className="rounded-xl border p-4 flex flex-col sm:flex-row gap-3 sm:items-end"
        style={{ borderColor: "var(--color-border)", background: "var(--color-surface)" }}
      >
        <div className="flex-1">
          <label className="block text-xs mb-1" style={{ color: "var(--color-muted)" }}>Version A run</label>
          <select
            value={traceIdA}
            onChange={(e) => setTraceIdA(e.target.value)}
            className="w-full rounded-lg px-3 py-2 text-sm"
            style={{ background: "var(--color-surface-raised)", color: "var(--color-text)", border: "1px solid var(--color-border)" }}
          >
            <option value="">Select version</option>
            {traces.map((t) => (
              <option key={t.run_id} value={t.run_id}>{t.run_id} ({t.agent_version})</option>
            ))}
          </select>
        </div>

        <div className="flex-1">
          <label className="block text-xs mb-1" style={{ color: "var(--color-muted)" }}>Version B run</label>
          <select
            value={traceIdB}
            onChange={(e) => setTraceIdB(e.target.value)}
            className="w-full rounded-lg px-3 py-2 text-sm"
            style={{ background: "var(--color-surface-raised)", color: "var(--color-text)", border: "1px solid var(--color-border)" }}
          >
            <option value="">Select version</option>
            {traces.map((t) => (
              <option key={t.run_id} value={t.run_id}>{t.run_id} ({t.agent_version})</option>
            ))}
          </select>
        </div>

        <button
          onClick={() => handleCompare()}
          disabled={loading}
          className="px-4 py-2 rounded-lg text-sm font-medium"
          style={{ background: "var(--color-accent)", color: "#0a0a14" }}
        >
          {loading ? "Comparing..." : "Compare"}
        </button>
      </div>

      {error && (
        <p className="text-sm" style={{ color: "var(--color-danger)" }}>{error}</p>
      )}

      {result && (
        <>
          <DeployGateHero comparison={result.structured_metrics} />

          {m && (
            <section className="grid grid-cols-2 lg:grid-cols-3 gap-4">
              <MetricCard
                icon={Clock}
                label="Latency A vs B"
                value={`${m.latency_ms_a}ms -> ${m.latency_ms_b}ms`}
                delta={`${m.latency_delta_pct ?? m.latency_change_pct ?? 0}%`}
                deltaGood={(m.latency_delta_pct ?? m.latency_change_pct ?? 0) <= 5}
              />
              <MetricCard
                icon={DollarSign}
                label="Cost"
                value={`$${(m.cost ?? 0).toFixed(4)}`}
                delta={`${m.cost_delta_pct ?? 0}%`}
                deltaGood={(m.cost_delta_pct ?? 0) <= 0}
              />
              <MetricCard
                icon={CheckCircle2}
                label="Task completion delta"
                value={`${m.task_completion_delta_pct ?? 0}pt`}
              />
            </section>
          )}

          <div
            className="rounded-xl border p-4"
            style={{ borderColor: "var(--color-border)", background: "var(--color-surface)" }}
          >
            <p className="text-xs uppercase tracking-wide mb-3" style={{ color: "var(--color-muted)" }}>
              Grounded explanation
            </p>
            <pre
              className="text-sm whitespace-pre-wrap"
              style={{ fontFamily: "var(--font-mono)", color: "var(--color-text)" }}
            >
              {result.human_readable_report}
            </pre>
          </div>
        </>
      )}
    </div>
  );
}
