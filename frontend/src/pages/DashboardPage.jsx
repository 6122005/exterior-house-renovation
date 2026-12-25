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
      "Your own projects stay saved under your browser id — you can come back after clicking " +
      '"Back to my projects" on the dashboard footer.';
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
    <main className="mx-auto max-w-6xl px-4 py-8">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-3xl font-semibold">Your projects</h1>
          <p className="mt-2 max-w-2xl text-stone-600">
            Upload a house photo, mark regions, set a scale, try materials, preview the outside,
            and download a cost report as PDF. Demo rates are in INR and are not market quotes.
          </p>
        </div>
        <p className={`text-sm ${online ? "text-green-800" : "text-red-800"}`}>
          {online === null
            ? "Checking the server…"
            : online
              ? `Server connected · v${health?.version || "?"}`
              : "Server is not running"}
        </p>
      </div>

      {online && health?.sample_project && (
        <div className="mt-4 flex flex-wrap gap-2 rounded-2xl border border-stone-200 bg-stone-50 p-4">
          <button
            type="button"
            className="rounded-lg bg-stone-800 px-4 py-2 text-sm text-white hover:bg-stone-900"
            onClick={handleOpenSample}
          >
            Open sample house
          </button>
          <button
            type="button"
            className="rounded-lg border border-stone-300 px-4 py-2 text-sm"
            onClick={handleBackToOwnProjects}
          >
            Back to my projects
          </button>
          <p className="text-sm text-stone-600 sm:w-full">
            The sample is rebuilt on every server start so reviewers always see the same demo.
          </p>
        </div>
      )}

      <form onSubmit={handleCreate} className="mt-6 rounded-2xl border border-stone-200 bg-white p-4 shadow-sm">
        <label htmlFor="project-name" className="block text-sm font-medium">
          New project
        </label>
        <div className="mt-2 flex flex-col gap-2 sm:flex-row">
          <input
            id="project-name"
            className="w-full rounded-lg border border-stone-300 px-3 py-2"
            value={name}
            onChange={(event) => setName(event.target.value)}
            placeholder="Front of the house"
            maxLength={80}
            required
          />
          <button
            type="submit"
            className="rounded-lg bg-orange-800 px-4 py-2 text-white hover:bg-orange-900 disabled:opacity-50"
            disabled={saving || !online}
          >
            {saving ? "Creating…" : "Create project"}
          </button>
        </div>
      </form>

      <div className="mt-4">
        <StatusMessage>{error}</StatusMessage>
      </div>

      {loading ? (
        <p className="mt-6 text-stone-600">Loading projects…</p>
      ) : projects.length === 0 && online ? (
        <div className="mt-6 rounded-2xl border border-dashed border-stone-300 bg-white p-8 text-center">
          <p className="text-lg font-medium">No projects yet</p>
          <p className="mt-2 text-stone-600">
            Create a project or open the sample house to see the full workflow.
          </p>
        </div>
      ) : (
        <ul className="mt-6 grid gap-4 md:grid-cols-2">
          {projects.map((project) => (
            <li key={project.id} className="rounded-2xl border border-stone-200 bg-white p-4 shadow-sm">
              {renamingId === project.id ? (
                <div className="flex gap-2">
                  <input
                    className="w-full rounded-lg border border-stone-300 px-3 py-2"
                    value={renameValue}
                    onChange={(event) => setRenameValue(event.target.value)}
                    maxLength={80}
                  />
                  <button
                    type="button"
                    className="rounded-lg bg-orange-800 px-3 py-2 text-white"
                    onClick={() => handleRename(project.id)}
                  >
                    Save
                  </button>
                </div>
              ) : (
                <h2 className="text-lg font-semibold">{project.name}</h2>
              )}
              <p className="mt-2 text-sm text-stone-600">
                {project.has_image
                  ? `Photo ready · ${project.image_width} × ${project.image_height}`
                  : "No photo yet"}
              </p>
              <p className="mt-1 text-sm text-stone-500">
                Updated {new Date(project.updated_at).toLocaleString()}
              </p>
              <div className="mt-4 flex flex-wrap gap-2">
                <Link
                  to={`/projects/${project.id}`}
                  className="rounded-lg bg-orange-800 px-3 py-2 text-sm text-white"
                >
                  Open
                </Link>
                <button
                  type="button"
                  className="rounded-lg border border-stone-300 px-3 py-2 text-sm"
                  onClick={() => {
                    setRenamingId(project.id);
                    setRenameValue(project.name);
                  }}
                >
                  Rename
                </button>
                <button
                  type="button"
                  className="rounded-lg border border-red-300 px-3 py-2 text-sm text-red-800"
                  onClick={() => handleDelete(project)}
                >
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