import { useEffect, useState } from "react";
import { Link, Route, Routes } from "react-router-dom";
import DashboardPage from "./pages/DashboardPage.jsx";
import ProjectPage from "./pages/ProjectPage.jsx";
import { getClientId } from "./services/clientId";

function NotFound() {
  return (
    <main className="mx-auto max-w-lg p-8 text-center">
      <h1 className="text-2xl font-semibold">Page not found</h1>
      <Link to="/" className="mt-4 inline-block text-orange-800">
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
    } catch {
      setCopied(false);
    }
  }

  return (
    <div className="min-h-screen">
      <header className="border-b border-stone-200 bg-white">
        <div className="mx-auto flex max-w-6xl items-center justify-between gap-4 px-4 py-4">
          <Link to="/" className="text-lg font-semibold text-stone-900">
            Exterior Planner
          </Link>
          <p className="text-sm text-stone-600">Mark the outside of a house from one photo</p>
        </div>
      </header>

      <Routes>
        <Route path="/" element={<DashboardPage />} />
        <Route path="/projects/:projectId" element={<ProjectPage />} />
        <Route path="*" element={<NotFound />} />
      </Routes>

      <footer className="mx-auto max-w-6xl px-4 py-8 text-sm text-stone-600">
        <p>
          This browser keeps its own projects with a saved id. That separates users, but it is
          not a login. Clearing browser data hides these projects.
        </p>
        <p className="mt-2 break-all">
          Browser id: {clientId || "…"}{" "}
          <button type="button" className="text-orange-800 underline" onClick={copyId}>
            {copied ? "Copied" : "Copy"}
          </button>
        </p>
      </footer>
    </div>
  );
}
