import { useEffect, useState } from "react";
import { Link, Route, Routes } from "react-router-dom";
import DashboardPage from "./pages/DashboardPage.jsx";
import ProjectPage from "./pages/ProjectPage.jsx";
import { getClientId } from "./services/clientId";

function NotFound() {
  return (
    <main className="mx-auto max-w-lg px-4 py-16 text-center">
      <p className="font-display text-3xl font-semibold text-stone-900">Page not found</p>
      <Link to="/" className="btn-primary mt-6 inline-block">
        Back to projects
      </Link>
    </main>
  );
}

export default function App() {
  const [clientId, setClientId] = useState("");
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    setClientId(getClientId());
  }, []);

  async function copyId() {
    try {
      await navigator.clipboard.writeText(clientId);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      setCopied(false);
    }
  }

  return (
    <div className="app-shell flex min-h-screen flex-col">
      <header className="glass-header sticky top-0 z-20">
        <div className="mx-auto flex max-w-6xl items-center justify-between gap-4 px-4 py-3.5">
          <Link to="/" className="flex items-center gap-3">
            <span
              className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-orange-600 to-orange-900 text-lg text-white shadow-md shadow-orange-900/30"
              aria-hidden
            >
              ⌂
            </span>
            <span>
              <span className="font-display block text-lg font-semibold leading-tight text-stone-900">
                Exterior Planner
              </span>
              <span className="hidden text-xs text-stone-500 sm:block">
                Renovation preview & cost estimate
              </span>
            </span>
          </Link>
          <p className="hidden max-w-xs text-right text-xs leading-snug text-stone-500 md:block">
            One photo · mark surfaces · materials · PDF report
          </p>
        </div>
      </header>

      <div className="flex-1">
        <Routes>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/projects/:projectId" element={<ProjectPage />} />
          <Route path="*" element={<NotFound />} />
        </Routes>
      </div>

      <footer className="mt-auto border-t border-stone-200/80 bg-white/60 px-4 py-6 backdrop-blur-sm">
        <div className="mx-auto max-w-6xl text-sm text-stone-600">
          <p>
            Projects stay on this browser via a saved id — not a login. Clearing browser data
            hides them.
          </p>
          <p className="mt-2 flex flex-wrap items-center gap-2 break-all">
            <span className="text-stone-500">Browser id:</span>
            <code className="rounded-md bg-stone-100 px-2 py-0.5 text-xs text-stone-800">
              {clientId || "…"}
            </code>
            <button type="button" className="btn-secondary px-2 py-1 text-xs" onClick={copyId}>
              {copied ? "Copied" : "Copy"}
            </button>
          </p>
        </div>
      </footer>
    </div>
  );
}