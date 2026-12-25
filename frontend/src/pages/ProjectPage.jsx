import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import MaterialsPanel from "../components/MaterialsPanel.jsx";
import PhotoUploader from "../components/PhotoUploader.jsx";
import EstimatePanel from "../components/EstimatePanel.jsx";
import PreviewPanel from "../components/PreviewPanel.jsx";
import RegionEditor from "../components/RegionEditor.jsx";
import ScalePanel from "../components/ScalePanel.jsx";
import StatusMessage from "../components/StatusMessage.jsx";
import StepBar from "../components/StepBar.jsx";
import {
  activateDesign,
  calculateEstimate,
  createDesign,
  createRegion,
  downloadReport,
  getEstimate,
  deleteProject,
  deleteRegion,
  errorMessage,
  fetchImageObjectUrl,
  fetchPreviewObjectUrl,
  getMeasurements,
  getProject,
  listDesigns,
  listMaterials,
  listRegions,
  redesign,
  renameProject,
  saveAssignments,
  updateDesignRates,
  setScale,
  updateMaterial,
  updateRegion,
  uploadImage,
} from "../services/api";

function currentStep(project, regions, measurements, designs, estimate) {
  if (!project?.has_image) return 1;
  if (!regions.length) return 2;
  if (!measurements?.scale_feet_per_pixel) return 3;
  if (!designs.some((design) => design.assignments.length)) return 4;
  if (!designs.some((design) => design.has_preview)) return 5;
  if (!estimate) return 6;
  return 6;
}

export default function ProjectPage() {
  const { projectId } = useParams();
  const navigate = useNavigate();
  const [project, setProject] = useState(null);
  const [regions, setRegions] = useState([]);
  const [measurements, setMeasurements] = useState(null);
  const [materials, setMaterials] = useState([]);
  const [designs, setDesigns] = useState([]);
  const [activeDesignId, setActiveDesignId] = useState("");
  const [imageUrl, setImageUrl] = useState("");
  const [previewUrl, setPreviewUrl] = useState("");
  const [htmlImage, setHtmlImage] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [uploadError, setUploadError] = useState("");
  const [regionError, setRegionError] = useState("");
  const [scaleError, setScaleError] = useState("");
  const [materialError, setMaterialError] = useState("");
  const [previewError, setPreviewError] = useState("");
  const [previewEngine, setPreviewEngine] = useState("opencv");
  const [estimate, setEstimate] = useState(null);
  const [estimateError, setEstimateError] = useState("");
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [saving, setSaving] = useState(false);
  const [notice, setNotice] = useState("");
  const [name, setName] = useState("");

  const activeDesign = designs.find((design) => design.id === activeDesignId) || designs[0];

  async function loadProject() {
    const nextProject = await getProject(projectId);
    const nextRegions = nextProject.has_image ? await listRegions(projectId) : [];
    const nextMeasurements = nextProject.has_image ? await getMeasurements(projectId) : null;
    const nextDesigns = nextProject.has_image ? await listDesigns(projectId) : [];
    const nextMaterials = await listMaterials();
    setProject(nextProject);
    setName(nextProject.name);
    setRegions(nextRegions);
    setMeasurements(nextMeasurements);
    setDesigns(nextDesigns);
    setMaterials(nextMaterials);
    const activeId = nextProject.active_design_id || nextDesigns[0]?.id || "";
    setActiveDesignId(activeId);
    if (activeId && nextDesigns.some((item) => item.id === activeId && item.has_estimate)) {
      try {
        setEstimate(await getEstimate(projectId, activeId));
      } catch {
        setEstimate(null);
      }
    } else {
      setEstimate(null);
    }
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

  useEffect(() => {
    if (!activeDesign?.has_preview) {
      setPreviewUrl("");
      return undefined;
    }
    let cancelled = false;
    let objectUrl = "";
    fetchPreviewObjectUrl(projectId, activeDesign.id)
      .then((url) => {
        if (cancelled) {
          URL.revokeObjectURL(url);
          return;
        }
        objectUrl = url;
        setPreviewUrl(url);
      })
      .catch((err) => {
        if (!cancelled) setPreviewError(errorMessage(err));
      });
    return () => {
      cancelled = true;
      if (objectUrl) URL.revokeObjectURL(objectUrl);
    };
  }, [projectId, activeDesign?.id, activeDesign?.preview_revision, activeDesign?.has_preview]);

  async function refreshRegionsAndMeasurements() {
    setRegions(await listRegions(projectId));
    setMeasurements(await getMeasurements(projectId));
  }

  async function handleFile(file) {
    if (project.has_image) {
      const message = regions.length
        ? "Replace this photo? Marked regions, scale, designs, and previews on it will be deleted."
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
      setMeasurements(null);
      setDesigns([]);
      setActiveDesignId("");
      setPreviewUrl("");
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
      setMeasurements(await getMeasurements(projectId));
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
      setMeasurements(await getMeasurements(projectId));
    } catch (err) {
      setRegionError(errorMessage(err));
      await refreshRegionsAndMeasurements();
    } finally {
      setSaving(false);
    }
  }

  async function handleDeleteRegion(regionId) {
    setSaving(true);
    setRegionError("");
    try {
      await deleteRegion(projectId, regionId);
      await refreshRegionsAndMeasurements();
      setDesigns(await listDesigns(projectId));
    } catch (err) {
      setRegionError(errorMessage(err));
    } finally {
      setSaving(false);
    }
  }

  async function handleScale(payload) {
    setSaving(true);
    setScaleError("");
    try {
      setMeasurements(await setScale(projectId, payload));
      setProject(await getProject(projectId));
      setRegions(await listRegions(projectId));
    } catch (err) {
      setScaleError(errorMessage(err));
    } finally {
      setSaving(false);
    }
  }

  async function handleManual(regionId, value) {
    setScaleError("");
    try {
      setRegions(await updateRegion(projectId, regionId, { manual_value: value }));
      setMeasurements(await getMeasurements(projectId));
    } catch (err) {
      setScaleError(errorMessage(err));
    }
  }

  async function handleSelectDesign(designId) {
    setActiveDesignId(designId);
    setMaterialError("");
    setEstimate(null);
    try {
      await activateDesign(projectId, designId);
      const nextDesigns = await listDesigns(projectId);
      setDesigns(nextDesigns);
      const picked = nextDesigns.find((item) => item.id === designId);
      if (picked?.has_estimate) {
        setEstimate(await getEstimate(projectId, designId));
      }
    } catch (err) {
      setMaterialError(errorMessage(err));
    }
  }

  async function handleCreateDesign(designName, copyFromId) {
    setMaterialError("");
    try {
      const created = await createDesign(projectId, {
        name: designName,
        copy_from_id: copyFromId || null,
      });
      setDesigns(await listDesigns(projectId));
      setActiveDesignId(created.id);
    } catch (err) {
      setMaterialError(errorMessage(err));
    }
  }

  async function handleAssign(designId, regionId, materialId) {
    setMaterialError("");
    try {
      const current = designs.find((design) => design.id === designId);
      const next = (current?.assignments || [])
        .filter((item) => item.region_id !== regionId)
        .map((item) => ({ region_id: item.region_id, material_id: item.material_id }));
      if (materialId) next.push({ region_id: regionId, material_id: materialId });
      const saved = await saveAssignments(projectId, designId, next);
      setDesigns((items) => items.map((item) => (item.id === saved.id ? saved : item)));
      setPreviewUrl("");
      setEstimate(null);
    } catch (err) {
      setMaterialError(errorMessage(err));
    }
  }

  async function handleUpdateMaterial(materialId, payload) {
    setMaterialError("");
    try {
      const updated = await updateMaterial(materialId, payload);
      setMaterials((items) => items.map((item) => (item.id === updated.id ? updated : item)));
    } catch (err) {
      setMaterialError(errorMessage(err));
    }
  }

  async function handleCalculateEstimate(designId) {
    setSaving(true);
    setEstimateError("");
    try {
      const body = await calculateEstimate(projectId, designId);
      setEstimate(body);
      setDesigns((items) =>
        items.map((item) =>
          item.id === designId
            ? { ...item, has_estimate: true, estimate_revision: body.estimate_revision }
            : item
        )
      );
    } catch (err) {
      setEstimateError(errorMessage(err));
    } finally {
      setSaving(false);
    }
  }

  async function handleUpdateEstimateRates(designId, regionId, payload) {
    setEstimateError("");
    try {
      const body = await updateDesignRates(projectId, designId, [
        { region_id: regionId, ...payload },
      ]);
      setEstimate(body);
    } catch (err) {
      setEstimateError(errorMessage(err));
    }
  }

  async function handleDownloadPdf(designId) {
    setEstimateError("");
    try {
      const design = designs.find((item) => item.id === designId);
      await downloadReport(projectId, designId, design?.name || "estimate");
    } catch (err) {
      setEstimateError(errorMessage(err));
    }
  }

  async function handlePreview(designId) {
    setSaving(true);
    setPreviewError("");
    try {
      const updated = await redesign(projectId, designId);
      setPreviewEngine(updated.preview_engine || "opencv");
      setDesigns((items) => items.map((item) => (item.id === updated.id ? updated : item)));
    } catch (err) {
      setPreviewError(errorMessage(err));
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

      <StepBar current={currentStep(project, regions, measurements, designs, estimate)} />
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
        <>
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
          {regions.length > 0 && (
            <ScalePanel
              image={htmlImage}
              width={project.image_width}
              height={project.image_height}
              regions={regions}
              measurements={measurements}
              busy={saving}
              error={scaleError}
              onSaveReference={handleScale}
              onSaveDoor={handleScale}
              onManual={handleManual}
            />
          )}
          {regions.length > 0 && (
            <MaterialsPanel
              materials={materials}
              regions={regions}
              designs={designs}
              activeDesignId={activeDesign?.id || ""}
              busy={saving}
              error={materialError}
              onCreateDesign={(designName) => handleCreateDesign(designName)}
              onDuplicateDesign={(designId, designName) => handleCreateDesign(designName, designId)}
              onSelectDesign={handleSelectDesign}
              onAssign={handleAssign}
              onUpdateMaterial={handleUpdateMaterial}
            />
          )}
          {regions.length > 0 && (
            <PreviewPanel
              design={activeDesign}
              beforeUrl={imageUrl}
              afterUrl={previewUrl}
              busy={saving}
              error={previewError}
              previewEngine={previewEngine}
              onPreview={handlePreview}
            />
          )}
          {regions.length > 0 && (
            <EstimatePanel
              design={activeDesign}
              estimate={estimate}
              busy={saving}
              error={estimateError}
              onCalculate={handleCalculateEstimate}
              onUpdateRates={handleUpdateEstimateRates}
              onDownloadPdf={handleDownloadPdf}
            />
          )}
        </>
      ) : (
        <p className="rounded-2xl border border-dashed border-stone-300 bg-white p-6 text-stone-600">
          Upload a photo to start marking walls, windows, doors, and railings.
        </p>
      )}
    </main>
  );
}
