import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import StatusMessage from "../components/StatusMessage.jsx";
import {
  checkHealth,
  createProject,
  deleteProject,
  errorMessage,
  listProjects,
  renameProject,
} from "../services/api";
import { restoreOwnClientId, useSampleClientId } from "../services/clientId";

export default function DashboardPage() {
  const navigate = useNavigate();
  const [online, setOnline] = useState(null);
  const [health, setHealth] = useState(null);
  const [projects, setProjects] = useState([]);
  const [loading, setLoading] = useState(true);
  const [name, setName] = useState("");
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);
  const [renamingId, setRenamingId] = useState(null);
  const [renameValue, setRenameValue] = useState("");

  async function load() {
    setLoading(true);
    setError("");
    try {
      const healthInfo = await checkHealth();
      setHealth(healthInfo);
      setOnline(true);
      setProjects(await listProjects());
    } catch (err) {
      setOnline(false);
      setError(errorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    document.title = "Projects · Exterior Planner";
    load();
  }, []);

  async function handleCreate(event) {
    event.preventDefault();
    setSaving(true);
    setError("");
    try {
      const project = await createProject(name);
      navigate(`/projects/${project.id}`);
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setSaving(false);
    }
  }

  function handleOpenSample() {
    if (!health?.sample_project) return;
    const message =
      "The sample house is shared and resets whenever the server restarts. " +
      "Your own projects stay saved under your browser id — use “Back to my projects” to return.";
    if (!window.confirm(message)) return;
    useSampleClientId(health.sample_project.client_id);
    navigate(`/projects/${health.sample_project.project_id}`);
  }

  function handleBackToOwnProjects() {
    restoreOwnClientId();
    load();
  }

  async function handleRename(projectId) {
    setError("");
    try {
      const updated = await renameProject(projectId, renameValue);
      setProjects((current) => current.map((item) => (item.id === projectId ? updated : item)));
      setRenamingId(null);
    } catch (err) {
      setError(errorMessage(err));
    }
  }

  async function handleDelete(project) {
    if (!window.confirm(`Delete ${project.name}? This removes the photo and marked regions.`)) {
      return;
    }
    setError("");
    try {
      await deleteProject(project.id);
      setProjects((current) => current.filter((item) => item.id !== project.id));
    } catch (err) {
      setError(errorMessage(err));
    }
  }

  return (
    <main className="mx-auto max-w-6xl px-4 py-8 md:py-10">
      <div className="flex flex-col gap-6 md:flex-row md:items-start md:justify-between">
        <div className="max-w-2xl">
          <p className="text-sm font-semibold uppercase tracking-wide text-orange-800/90">Dashboard</p>
          <h1 className="font-display mt-1 text-3xl font-semibold tracking-tight text-stone-900 md:text-4xl">
            Your projects
          </h1>
          <p className="mt-3 text-base leading-relaxed text-stone-600">
            Upload a house photo, mark regions, set scale, try materials, preview the exterior, and
            download a PDF cost report. Demo rates are in INR — not market quotes.
          </p>
        </div>
        <div className="shrink-0">
          {online === null ? (
            <span className="text-sm text-stone-500">Checking server…</span>
          ) : online ? (
            <span className="badge-online">Connected · v{health?.version || "?"}</span>
          ) : (
            <span className="badge-offline">Server offline</span>
          )}
        </div>
      </div>

      {online && health?.sample_project && (
        <div className="panel panel-accent mt-8 flex flex-wrap items-center gap-3">
          <button type="button" className="btn-ghost-dark" onClick={handleOpenSample}>
            Open sample house
          </button>
          <button type="button" className="btn-secondary" onClick={handleBackToOwnProjects}>
            Back to my projects
          </button>
          <p className="text-sm text-stone-600 sm:w-full">
            Sample project is rebuilt on every server start for demos and reviewers.
          </p>
        </div>
      )}

      <form onSubmit={handleCreate} className="panel mt-8">
        <label htmlFor="project-name" className="text-sm font-semibold text-stone-800">
          New project
        </label>
        <div className="mt-3 flex flex-col gap-3 sm:flex-row">
          <input
            id="project-name"
            className="input-field sm:flex-1"
            value={name}
            onChange={(event) => setName(event.target.value)}
            placeholder="e.g. Front facade renovation"
            maxLength={80}
            required
          />
          <button type="submit" className="btn-primary shrink-0 sm:px-8" disabled={saving || !online}>
            {saving ? "Creating…" : "Create project"}
          </button>
        </div>
      </form>

      <div className="mt-4">
        <StatusMessage>{error}</StatusMessage>
      </div>

      {loading ? (
        <div className="mt-10 flex justify-center">
          <div className="h-8 w-8 animate-spin rounded-full border-2 border-stone-200 border-t-orange-600" />
        </div>
      ) : projects.length === 0 && online ? (
        <div className="panel mt-8 border-dashed border-stone-300 bg-stone-50/50 py-14 text-center">
          <p className="font-display text-xl font-semibold text-stone-800">No projects yet</p>
          <p className="mt-2 text-stone-600">
            Create a project above or open the sample house to explore the full flow.
          </p>
        </div>
      ) : (
        <ul className="mt-8 grid gap-4 md:grid-cols-2">
          {projects.map((project) => (
            <li
              key={project.id}
              className="panel transition hover:shadow-md hover:shadow-stone-900/10"
            >
              {renamingId === project.id ? (
                <div className="flex gap-2">
                  <input
                    className="input-field"
                    value={renameValue}
                    onChange={(event) => setRenameValue(event.target.value)}
                    maxLength={80}
                  />
                  <button type="button" className="btn-primary shrink-0" onClick={() => handleRename(project.id)}>
                    Save
                  </button>
                </div>
              ) : (
                <h2 className="font-display text-lg font-semibold text-stone-900">{project.name}</h2>
              )}
              <p className="mt-2 text-sm text-stone-600">
                {project.has_image
                  ? `Photo · ${project.image_width} × ${project.image_height}`
                  : "No photo yet — start with upload"}
              </p>
              <p className="mt-1 text-xs text-stone-500">
                Updated {new Date(project.updated_at).toLocaleString()}
              </p>
              <div className="mt-4 flex flex-wrap gap-2">
                <Link to={`/projects/${project.id}`} className="btn-primary">
                  Open
                </Link>
                <button
                  type="button"
                  className="btn-secondary"
                  onClick={() => {
                    setRenamingId(project.id);
                    setRenameValue(project.name);
                  }}
                >
                  Rename
                </button>
                <button type="button" className="btn-danger" onClick={() => handleDelete(project)}>
                  Delete
                </button>
              </div>
            </li>
          ))}
        </ul>
      )}
    </main>
  );
}