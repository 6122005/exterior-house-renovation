import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import PhotoUploader from "../components/PhotoUploader.jsx";
import RegionEditor from "../components/RegionEditor.jsx";
import StatusMessage from "../components/StatusMessage.jsx";
import StepBar from "../components/StepBar.jsx";
import {
  createRegion,
  deleteProject,
  deleteRegion,
  errorMessage,
  fetchImageObjectUrl,
  getProject,
  listRegions,
  renameProject,
  updateRegion,
  uploadImage,
} from "../services/api";

export default function ProjectPage() {
  const { projectId } = useParams();
  const navigate = useNavigate();
  const [project, setProject] = useState(null);
  const [regions, setRegions] = useState([]);
  const [imageUrl, setImageUrl] = useState("");
  const [htmlImage, setHtmlImage] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [uploadError, setUploadError] = useState("");
  const [regionError, setRegionError] = useState("");
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [saving, setSaving] = useState(false);
  const [notice, setNotice] = useState("");
  const [name, setName] = useState("");

  async function loadProject() {
    const nextProject = await getProject(projectId);
    const nextRegions = nextProject.has_image ? await listRegions(projectId) : [];
    setProject(nextProject);
    setName(nextProject.name);
    setRegions(nextRegions);
    return nextProject;
  }

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError("");
    loadProject()
      .catch((err) => {
        if (!cancelled) setError(errorMessage(err));
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [projectId]);

  useEffect(() => {
    document.title = project ? `${project.name} · Exterior Planner` : "Project · Exterior Planner";
  }, [project]);

  useEffect(() => {
    if (!project?.has_image) {
      setImageUrl("");
      setHtmlImage(null);
      return undefined;
    }
    let cancelled = false;
    let objectUrl = "";
    fetchImageObjectUrl(project.id)
      .then((url) => {
        if (cancelled) {
          URL.revokeObjectURL(url);
          return;
        }
        objectUrl = url;
        setImageUrl(url);
        const image = new window.Image();
        image.onload = () => {
          if (!cancelled) setHtmlImage(image);
        };
        image.src = url;
      })
      .catch((err) => {
        if (!cancelled) setError(errorMessage(err));
      });
    return () => {
      cancelled = true;
      if (objectUrl) URL.revokeObjectURL(objectUrl);
    };
  }, [project?.id, project?.has_image, project?.image_revision]);

  async function handleFile(file) {
    if (project.has_image) {
      const message = regions.length
        ? "Replace this photo? All marked regions on it will be deleted."
        : "Replace this photo with the new one?";
      if (!window.confirm(message)) return;
    }
    setUploading(true);
    setProgress(0);
    setUploadError("");
    setNotice("");
    try {
      const result = await uploadImage(projectId, file, (event) => {
        if (event.total) setProgress(Math.round((event.loaded / event.total) * 100));
      });
      setProject(result.project);
      setRegions([]);
      const notes = [];
      if (result.resized) {
        notes.push("The original photo was kept. Marking uses a copy whose longest side is 2000 pixels.");
      }
      if (result.regions_cleared) {
        notes.push(`Removed ${result.regions_cleared} region${result.regions_cleared === 1 ? "" : "s"} because the photo changed.`);
      }
      setNotice(notes.join(" "));
    } catch (err) {
      setUploadError(errorMessage(err));
    } finally {
      setUploading(false);
    }
  }

  async function handleRename() {
    setError("");
    try {
      const updated = await renameProject(projectId, name);
      setProject(updated);
    } catch (err) {
      setError(errorMessage(err));
    }
  }

  async function handleDeleteProject() {
    if (!window.confirm(`Delete ${project.name}?`)) return;
    try {
      await deleteProject(projectId);
      navigate("/");
    } catch (err) {
      setError(errorMessage(err));
    }
  }

  async function handleCreateRegion(payload) {
    setSaving(true);
    setRegionError("");
    try {
      const next = await createRegion(projectId, payload);
      setRegions(next);
      return next[next.length - 1];
    } catch (err) {
      setRegionError(errorMessage(err));
      return null;
    } finally {
      setSaving(false);
    }
  }

  async function handleUpdateRegion(regionId, payload) {
    setSaving(true);
    setRegionError("");
    try {
      setRegions(await updateRegion(projectId, regionId, payload));
    } catch (err) {
      setRegionError(errorMessage(err));
      setRegions(await listRegions(projectId));
    } finally {
      setSaving(false);
    }
  }

  async function handleDeleteRegion(regionId) {
    setSaving(true);
    setRegionError("");
    try {
      await deleteRegion(projectId, regionId);
      setRegions(await listRegions(projectId));
    } catch (err) {
      setRegionError(errorMessage(err));
    } finally {
      setSaving(false);
    }
  }

  if (loading) {
    return <main className="mx-auto max-w-6xl px-4 py-8">Loading project…</main>;
  }

  if (!project) {
    return (
      <main className="mx-auto max-w-6xl px-4 py-8">
        <StatusMessage>{error || "This project is not on this browser."}</StatusMessage>
        <Link to="/" className="mt-4 inline-block text-orange-800">
          Back to projects
        </Link>
      </main>
    );
  }

  return (
    <main className="mx-auto max-w-6xl space-y-4 px-4 py-8">
      <Link to="/" className="text-sm text-orange-800">
        Back to projects
      </Link>
      <div className="flex flex-col gap-3 sm:flex-row sm:items-end">
        <div className="flex-1">
          <label htmlFor="rename" className="text-sm font-medium">
            Project name
          </label>
          <input
            id="rename"
            className="mt-1 w-full rounded-lg border border-stone-300 px-3 py-2"
            value={name}
            maxLength={80}
            onChange={(event) => setName(event.target.value)}
          />
        </div>
        <button type="button" className="rounded-lg border border-stone-300 px-4 py-2" onClick={handleRename}>
          Save name
        </button>
        <button type="button" className="rounded-lg border border-red-300 px-4 py-2 text-red-800" onClick={handleDeleteProject}>
          Delete project
        </button>
      </div>

      <StepBar current={project.has_image ? 2 : 1} />
      <StatusMessage>{error}</StatusMessage>
      <StatusMessage tone="info">{notice}</StatusMessage>

      <PhotoUploader
        project={project}
        imageUrl={imageUrl}
        uploading={uploading}
        progress={progress}
        error={uploadError}
        onFile={handleFile}
      />

      {project.has_image && htmlImage ? (
        <RegionEditor
          image={htmlImage}
          width={project.image_width}
          height={project.image_height}
          regions={regions}
          busy={saving}
          error={regionError}
          onCreate={handleCreateRegion}
          onUpdate={handleUpdateRegion}
          onDelete={handleDeleteRegion}
        />
      ) : (
        <p className="rounded-2xl border border-dashed border-stone-300 bg-white p-6 text-stone-600">
          Upload a photo to start marking walls, windows, doors, and railings.
        </p>
      )}
    </main>
  );
}
