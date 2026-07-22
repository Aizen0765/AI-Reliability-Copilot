export const latestComparison = {
  comparison_id: "cmp_9f21a",
  version_a: "v2.3.0",
  version_b: "v2.3.1",
  regression_detected: false,
  confidence_score: 0.92,
  risk_level: "low",
  hard_gate_triggered: false,
  metrics: {
    latency_ms_b: 1217,
    latency_change_pct: 3.1,
    task_completed_a: 0.97,
    task_completed_b: 0.96,
    cost_a: 0.0041,
    cost_b: 0.0044,
  },
};

export const recentComparisons = [
  { comparison_id: "cmp_9f21a", version_a: "v2.3.0", version_b: "v2.3.1", risk_level: "low", confidence_score: 0.92, regression_detected: false },
  { comparison_id: "cmp_8c04d", version_a: "v2.2.4", version_b: "v2.3.0", risk_level: "medium", confidence_score: 0.78, regression_detected: true },
  { comparison_id: "cmp_77b1e", version_a: "v2.2.0", version_b: "v2.2.4", risk_level: "low", confidence_score: 0.95, regression_detected: false },
  { comparison_id: "cmp_6a3f2", version_a: "v2.1.5", version_b: "v2.2.0", risk_level: "high", confidence_score: 0.61, regression_detected: true },
  { comparison_id: "cmp_5d90c", version_a: "v2.1.0", version_b: "v2.1.5", risk_level: "low", confidence_score: 0.98, regression_detected: false },
];

export const riskTrend = recentComparisons.slice().reverse().map((c) => ({
  label: `${c.version_a}→${c.version_b}`,
  confidence: Math.round(c.confidence_score * 100),
  risk_level: c.risk_level,
}));