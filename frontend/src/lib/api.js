import axios from "axios";

function resolveBaseURL() {
  if (typeof window !== "undefined" && window.location.hostname.endsWith(".app.github.dev")) {
    // Codespaces forwards ports as https://<name>-<port>.app.github.dev
    return `${window.location.protocol}//${window.location.hostname.replace(/-5173\./, "-8000.")}`;
  }
  return "http://127.0.0.1:8000";
}

const api = axios.create({
  baseURL: resolveBaseURL(),
});

// GET /api/traces -> { traces: [...] }
export async function fetchTraces() {
  const res = await api.get("/api/traces");
  return res.data.traces;
}

// GET /api/traces/{run_id} -> single trace with steps[]
// NOTE: needs to be added on the backend.
export async function fetchTraceDetail(runId) {
  const res = await api.get(`/api/traces/${encodeURIComponent(runId)}`);
  return res.data;
}

// POST /api/traces -> log a new trace
export async function logTrace(trace) {
  const res = await api.post("/api/traces", trace);
  return res.data;
}

// POST /api/evals/compare -> { evaluation_summary, structured_metrics, human_readable_report, meta, status }
export async function compareTraces(traceIdA, traceIdB) {
  const res = await api.post("/api/evals/compare", {
    trace_id_a: traceIdA,
    trace_id_b: traceIdB,
  });
  return res.data;
}

// GET /api/comparisons -> list of previously computed comparisons
// NOTE: needs to be added on the backend (persist each /api/evals/compare result).
export async function fetchComparisons() {
  const res = await api.get("/api/comparisons");
  return res.data.comparisons ?? res.data;
}

export default api;
