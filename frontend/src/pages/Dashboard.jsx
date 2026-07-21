import { useEffect, useState } from "react";
import { Clock, DollarSign, CheckCircle2, Layers } from "lucide-react";
import DeployGateHero from "../components/dashboard/DeployGateHero";
import MetricCard from "../components/dashboard/MetricCard";
import RiskTrendChart from "../components/dashboard/RiskTrendChart";
import RecentComparisons from "../components/dashboard/RecentComparisons";
import { fetchComparisons, fetchTraces } from "../lib/api";
import { latestComparison as mockLatest, recentComparisons as mockRecent, riskTrend as mockTrend } from "../lib/mockData";

export default function Dashboard() {
  const [comparisons, setComparisons] = useState(null);
  const [tracesCount, setTracesCount] = useState(null);
  const [usingMock, setUsingMock] = useState(false);

  useEffect(() => {
    fetchComparisons()
      .then((data) => setComparisons(data))
      .catch(() => {
        setComparisons(mockRecent);
        setUsingMock(true);
      });

    fetchTraces()
      .then((data) => setTracesCount(data.length))
      .catch(() => setTracesCount(null));
  }, []);

  if (!comparisons) {
    return <p className="text-sm" style={{ color: "var(--color-muted)" }}>Loading dashboard...</p>;
  }

  const latest = comparisons[0] || mockLatest;
  const m = latest.metrics || mockLatest.metrics;
  const trend = comparisons
    .slice()
    .reverse()
    .map((c) => ({
      label: `${c.version_a}->${c.version_b}`,
      confidence: Math.round(c.confidence_score * 100),
      risk_level: c.risk_level,
    }));

  return (
    <>
      {usingMock && (
        <p className="text-xs" style={{ color: "var(--color-warning)" }}>
          Backend GET /api/comparisons isn't available yet — showing mock history for now.
        </p>
      )}

      <DeployGateHero comparison={latest} />

      <section className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard
          icon={Clock}
          label="Latency"
          value={m.latency_ms_b ? `${m.latency_ms_b}ms` : "-"}
          delta={m.latency_change_pct !== undefined ? `+${m.latency_change_pct}%` : undefined}
          deltaGood={(m.latency_change_pct ?? 0) <= 5}
        />
        <MetricCard
          icon={CheckCircle2}
          label="Task completion"
          value={m.task_completed_b !== undefined ? `${Math.round(m.task_completed_b * 100)}%` : "-"}
        />
        <MetricCard
          icon={DollarSign}
          label="Cost / run"
          value={m.cost_b !== undefined ? `$${m.cost_b.toFixed(4)}` : "-"}
        />
        <MetricCard
          icon={Layers}
          label="Traces evaluated"
          value={tracesCount !== null ? tracesCount : "-"}
        />
      </section>

      <section className="grid grid-cols-1 lg:grid-cols-5 gap-4">
        <div className="lg:col-span-3">
          <RiskTrendChart data={trend.length ? trend : mockTrend} />
        </div>
        <div className="lg:col-span-2">
          <RecentComparisons comparisons={comparisons} />
        </div>
      </section>
    </>
  );
}
