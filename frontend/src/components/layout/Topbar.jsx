export default function Topbar() {
  return (
    <header
      className="flex items-center justify-between px-6 py-4 border-b"
      style={{ borderColor: "var(--color-border)" }}
    >
      <div>
        <h2 className="text-lg font-semibold" style={{ fontFamily: "var(--font-display)" }}>
          Overview
        </h2>
        <p className="text-xs mt-0.5" style={{ color: "var(--color-muted)" }}>
          Agent regression monitoring
        </p>
      </div>
      <span
        className="text-xs px-2.5 py-1 rounded-full border"
        style={{ borderColor: "var(--color-border)", color: "var(--color-muted)", fontFamily: "var(--font-mono)" }}
      >
        staging
      </span>
    </header>
  );
}
