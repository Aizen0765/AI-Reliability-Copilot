import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import { ArrowLeft } from "lucide-react";
import { fetchTraceDetail } from "../lib/api";

export default function TraceDetail() {
  const { runId } = useParams();
  const [trace, setTrace] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchTraceDetail(runId)
      .then(setTrace)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, [runId]);

  return (
    <div className="flex flex-col gap-4">
      <Link
        to="/traces"
        className="inline-flex items-center gap-1.5 text-sm w-fit"
        style={{ color: "var(--color-muted)" }}
      >
        <ArrowLeft size={14} /> Back to traces
      </Link>

      {loading && (
        <p className="text-sm" style={{ color: "var(--color-muted)" }}>Loading trace...</p>
      )}

      {error && (
        <p className="text-sm" style={{ color: "var(--color-danger)" }}>
          Could not load trace: {error}. This page needs the GET /api/traces/{"{run_id}"} endpoint on the backend.
        </p>
      )}

      {trace && (
        <>
          <div
            className="rounded-xl border p-4 flex flex-wrap gap-6"
            style={{ borderColor: "var(--color-border)", background: "var(--color-surface)" }}
          >
            <div>
              <p className="text-xs" style={{ color: "var(--color-muted)" }}>Run ID</p>
              <p style={{ fontFamily: "var(--font-mono)" }}>{trace.run_id}</p>
            </div>
            <div>
              <p className="text-xs" style={{ color: "var(--color-muted)" }}>Version</p>
              <p style={{ fontFamily: "var(--font-mono)" }}>{trace.agent_version}</p>
            </div>
            <div>
              <p className="text-xs" style={{ color: "var(--color-muted)" }}>Completed</p>
              <p style={{ color: trace.task_completed ? "var(--color-safe)" : "var(--color-danger)" }}>
                {trace.task_completed ? "yes" : "no"}
              </p>
            </div>
            <div>
              <p className="text-xs" style={{ color: "var(--color-muted)" }}>Total latency</p>
              <p style={{ fontFamily: "var(--font-mono)" }}>{trace.total_latency}s</p>
            </div>
          </div>

          <div
            className="rounded-xl border"
            style={{ borderColor: "var(--color-border)", background: "var(--color-surface)" }}
          >
            <p className="text-xs uppercase tracking-wide px-4 pt-4 pb-2" style={{ color: "var(--color-muted)" }}>
              Steps
            </p>
            <ul>
              {(trace.steps || []).map((s, i) => (
                <li
                  key={i}
                  className="px-4 py-3 border-t"
                  style={{ borderColor: "var(--color-border)" }}
                >
                  <div className="flex items-center justify-between">
                    <span style={{ fontFamily: "var(--font-mono)" }}>{s.tool}</span>
                    <span
                      className="text-xs px-2 py-0.5 rounded-full"
                      style={{
                        color: s.status === "success" ? "var(--color-safe)" : "var(--color-danger)",
                        background: s.status === "success" ? "rgba(52,211,153,0.12)" : "rgba(244,63,94,0.12)",
                      }}
                    >
                      {s.status}
                    </span>
                  </div>
                  <p className="text-xs mt-1" style={{ color: "var(--color-muted)" }}>
                    args: {JSON.stringify(s.args)}
                  </p>
                  <p className="text-xs mt-1" style={{ color: "var(--color-muted)" }}>
                    output: {String(s.output).slice(0, 200)}
                  </p>
                </li>
              ))}
              {(!trace.steps || trace.steps.length === 0) && (
                <li className="px-4 py-3 text-sm" style={{ color: "var(--color-muted)" }}>
                  No steps recorded.
                </li>
              )}
            </ul>
          </div>
        </>
      )}
    </div>
  );
}
