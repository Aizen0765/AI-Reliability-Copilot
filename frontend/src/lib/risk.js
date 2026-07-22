export const RISK = {
  low: { label: "Low risk", color: "var(--color-safe)", verdict: "SAFE TO DEPLOY" },
  medium: { label: "Medium risk", color: "var(--color-warning)", verdict: "REVIEW BEFORE DEPLOY" },
  high: { label: "High risk", color: "var(--color-danger)", verdict: "DEPLOY BLOCKED" },
};

export function riskOf(level) {
  return RISK[level] ?? RISK.medium;
}