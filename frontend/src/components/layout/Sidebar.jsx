import { NavLink } from "react-router-dom";
import { LayoutDashboard, Activity, GitCompare, Sparkles, Settings } from "lucide-react";

const NAV = [
  { label: "Dashboard", icon: LayoutDashboard, to: "/" },
  { label: "Traces", icon: Activity, to: "/traces" },
  { label: "Comparisons", icon: GitCompare, to: "/comparisons" },
  { label: "Explanations", icon: Sparkles, to: "/explanations" },
  { label: "Settings", icon: Settings, to: "/settings" },
];

export default function Sidebar() {
  return (
    <aside
      className="w-56 shrink-0 border-r flex flex-col py-6 px-3"
      style={{ borderColor: "var(--color-border)", background: "var(--color-surface)" }}
    >
      <p
        className="text-sm font-semibold px-2 mb-8"
        style={{ fontFamily: "var(--font-display)" }}
      >
        Reliability Copilot
      </p>
      <nav className="flex flex-col gap-1">
        {NAV.map(({ label, icon: Icon, to }) => (
          <NavLink
            key={label}
            to={to}
            className="flex items-center gap-2.5 px-2.5 py-2 rounded-lg text-sm"
            style={({ isActive }) => ({
              color: isActive ? "var(--color-text)" : "var(--color-muted)",
              background: isActive ? "var(--color-surface-raised)" : "transparent",
            })}
          >
            <Icon size={16} />
            {label}
          </NavLink>
        ))}
      </nav>
    </aside>
  );
}
