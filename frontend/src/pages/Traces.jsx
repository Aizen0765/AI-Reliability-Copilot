import { useEffect, useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { fetchTraces } from "../lib/api";

export default function Traces() {
  const [traces, setTraces] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [selected, setSelected] = useState([]);
  const navigate = useNavigate();

  useEffect(() => {
    fetchTraces()
      .then(setTraces)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  function toggleSelect(runId) {
    setSelected((prev) => {
      if (prev.includes(runId)) return prev.filter((id) => id !== runId);
      if (prev.length >= 2) return [prev[1], runId];
      return [...prev, runId];
    });
  }

  function compareSelected() {
    if (selected.length !== 2) return;
    const [a, b] = selected;
    navigate(`/comparisons?a=${encodeURIComponent(a)}&b=${encodeURIComponent(b)}`);
  }

  return (
    <div className="flex flex-col gap-3">
      {selected.length > 0 && (
        <div
          className="rounded-xl border p-3 flex items-center justify-between"
          style={{ borderColor: "var(--color-border)", background: "var(--color-surface)" }}
        >
          <p className="text-sm" style={{ color: "var(--color-muted)" }}>
            {selected.length === 2
              ? `Selected: ${selected[0]} vs ${selected[1]}`
              : `Selected: ${selected[0]} (pick one more to compare)`}
          </p>
          <button
            onClick={compareSelected}
            disabled={selected.length !== 2}
            className="px-4 py-1.5 rounded-lg text-sm font-medium disabled:opacity-40"
            style={{ background: "var(--color-accent)", color: "#0a0a14" }}
          >
            Compare selected
          </button>
        </div>
      )}

      <div
        className="rounded-xl border overflow-hidden"
        style={{ borderColor: "var(--color-border)", background: "var(--color-surface)" }}
      >
        <p
          className="text-xs uppercase tracking-wide px-4 pt-4 pb-2"
          style={{ color: "var(--color-muted)" }}
        >
          Traces
        </p>

        {loading && (
          <p className="px-4 pb-4 text-sm" style={{ color: "var(--color-muted)" }}>
            Loading traces...
          </p>
        )}

        {error && (
          <p className="px-4 pb-4 text-sm" style={{ color: "var(--color-danger)" }}>
            Could not reach backend: {error}. Make sure your FastAPI server is running on port 8000.
          </p>
        )}

        {!loading && !error && traces.length === 0 && (
          <p className="px-4 pb-4 text-sm" style={{ color: "var(--color-muted)" }}>
            No traces logged yet.
          </p>
        )}

        {!loading && !error && traces.length > 0 && (
          <table className="w-full text-sm">
            <thead>
              <tr style={{ borderTop: "1px solid var(--color-border)" }}>
                <th className="text-left px-4 py-2 font-normal" style={{ color: "var(--color-muted)" }}></th>
                <th className="text-left px-4 py-2 font-normal" style={{ color: "var(--color-muted)" }}>Run ID</th>
                <th className="text-left px-4 py-2 font-normal" style={{ color: "var(--color-muted)" }}>Version</th>
                <th className="text-left px-4 py-2 font-normal" style={{ color: "var(--color-muted)" }}>Completed</th>
                <th className="text-left px-4 py-2 font-normal" style={{ color: "var(--color-muted)" }}>Latency</th>
                <th className="text-left px-4 py-2 font-normal" style={{ color: "var(--color-muted)" }}></th>
              </tr>
            </thead>
            <tbody>
              {traces.map((t) => {
                const isSelected = selected.includes(t.run_id);
                return (
                  <tr
                    key={t.run_id}
                    style={{
                      borderTop: "1px solid var(--color-border)",
                      background: isSelected ? "var(--color-surface-raised)" : "transparent",
                    }}
                  >
                    <td className="px-4 py-2">
                      <input
                        type="checkbox"
                        checked={isSelected}
                        onChange={() => toggleSelect(t.run_id)}
                      />
                    </td>
                    <td className="px-4 py-2" style={{ fontFamily: "var(--font-mono)" }}>{t.run_id}</td>
                    <td className="px-4 py-2" style={{ fontFamily: "var(--font-mono)" }}>{t.agent_version}</td>
                    <td className="px-4 py-2">
                      {t.task_completed ? (
                        <span style={{ color: "var(--color-safe)" }}>yes</span>
                      ) : (
                        <span style={{ color: "var(--color-danger)" }}>no</span>
                      )}
                    </td>
                    <td className="px-4 py-2" style={{ fontFamily: "var(--font-mono)" }}>{t.total_latency}s</td>
                    <td className="px-4 py-2">
                      <Link to={`/traces/${encodeURIComponent(t.run_id)}`} style={{ color: "var(--color-accent)" }} className="text-xs">
                        View
                      </Link>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
