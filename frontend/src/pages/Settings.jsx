export default function Settings() {
  return (
    <div
      className="rounded-xl border p-6 flex flex-col gap-4 max-w-md"
      style={{ borderColor: "var(--color-border)", background: "var(--color-surface)" }}
    >
      <div>
        <p className="text-xs" style={{ color: "var(--color-muted)" }}>Backend URL</p>
        <p style={{ fontFamily: "var(--font-mono)" }}>http://127.0.0.1:8000</p>
      </div>
      <div>
        <p className="text-xs" style={{ color: "var(--color-muted)" }}>Environment</p>
        <p style={{ fontFamily: "var(--font-mono)" }}>staging</p>
      </div>
      <div>
        <p className="text-xs" style={{ color: "var(--color-muted)" }}>Frontend</p>
        <p style={{ fontFamily: "var(--font-mono)" }}>React + Vite, Tailwind v4</p>
      </div>
    </div>
  );
}
