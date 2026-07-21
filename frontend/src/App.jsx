import { Routes, Route } from "react-router-dom";
import Sidebar from "./components/layout/Sidebar";
import Topbar from "./components/layout/Topbar";
import Dashboard from "./pages/Dashboard";
import Traces from "./pages/Traces";
import TraceDetail from "./pages/TraceDetail";
import Comparisons from "./pages/Comparisons";
import Explanations from "./pages/Explanations";
import Settings from "./pages/Settings";

export default function App() {
  return (
    <div className="min-h-screen flex">
      <Sidebar />
      <div className="flex-1 flex flex-col">
        <Topbar />
        <main className="p-6 max-w-5xl w-full mx-auto flex flex-col gap-6">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/traces" element={<Traces />} />
            <Route path="/traces/:runId" element={<TraceDetail />} />
            <Route path="/comparisons" element={<Comparisons />} />
            <Route path="/explanations" element={<Explanations />} />
            <Route path="/settings" element={<Settings />} />
          </Routes>
        </main>
      </div>
    </div>
  );
}
