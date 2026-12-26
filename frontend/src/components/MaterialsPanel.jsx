import { useMemo, useState } from "react";
import { apiAssetUrl } from "../services/api";

const CATEGORIES = [
  { id: "", label: "All" },
  { id: "paint", label: "Paint" },
  { id: "cladding", label: "Cladding" },
  { id: "tiles", label: "Tiles" },
  { id: "texture", label: "Texture" },
  { id: "panels", label: "Panels" },
  { id: "railing", label: "Railing" },
];

export default function MaterialsPanel({
  materials,
  regions,
  designs,
  activeDesignId,
  busy,
  error,
  onCreateDesign,
  onDuplicateDesign,
  onSelectDesign,
  onAssign,
  onUpdateMaterial,
  onGoToRegions,
}) {
  const [category, setCategory] = useState("");
  const [designName, setDesignName] = useState("Design 1");
  const [editingId, setEditingId] = useState("");
  const active = designs.find((design) => design.id === activeDesignId) || designs[0];
  const assignmentMap = useMemo(() => {
    const map = {};
    (active?.assignments || []).forEach((item) => {
      map[item.region_id] = item.material_id;
    });
    return map;
  }, [active]);

  const editableRegions = regions.filter((region) => !region.opening);
  const assignedCount = editableRegions.filter((region) => assignmentMap[region.id]).length;
  const allAssigned = editableRegions.length > 0 && assignedCount === editableRegions.length;

  const visibleMaterials = category
    ? materials.filter((material) => material.category === category)
    : materials;

  return (
    <section className="panel">
      <h2 className="panel-title">4. Choose materials</h2>
      <p className="panel-lead">
        You do <strong>not</strong> pick materials by clicking the catalogue cards. Assign each
        material from the <strong>dropdown next to a wall or railing</strong> you marked in step 2.
      </p>

      <ol className="mt-4 list-decimal space-y-2 rounded-xl border border-orange-200/80 bg-orange-50/60 px-5 py-4 text-sm text-stone-800">
        <li>Create or select a design (a saved material plan).</li>
        <li>For each region below, choose a material from the dropdown.</li>
        <li>When every wall / railing has a material, click <strong>Continue</strong>.</li>
      </ol>

      {editableRegions.length === 0 ? (
        <div className="mt-5 rounded-xl border border-amber-300 bg-amber-50 px-4 py-4 text-sm text-amber-950">
          <p className="font-semibold">No surfaces to paint yet</p>
          <p className="mt-1">
            Windows and doors are openings — they are not painted. Go back to{" "}
            <strong>Mark regions</strong> and add at least one{" "}
            <strong>main wall, balcony, railing,</strong> or similar surface, then return here.
          </p>
          {onGoToRegions && (
            <button type="button" className="btn-primary mt-3" onClick={onGoToRegions}>
              Go to step 2 — Mark regions
            </button>
          )}
        </div>
      ) : (
        <div className="mt-5 rounded-xl border-2 border-orange-300/70 bg-white p-4 shadow-sm">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h3 className="text-base font-semibold text-stone-900">Assign materials to your regions</h3>
            <span
              className={`rounded-full px-3 py-1 text-xs font-semibold ${
                allAssigned ? "bg-green-100 text-green-900" : "bg-stone-100 text-stone-700"
              }`}
            >
              {assignedCount} of {editableRegions.length} assigned
            </span>
          </div>

          {!designs.length ? (
            <p className="mt-3 text-sm text-stone-600">
              Start by creating a design — it stores your material choices for this project.
            </p>
          ) : null}

          <div className="mt-3 flex flex-col gap-2 sm:flex-row">
            <input
              className="input-field sm:flex-1"
              value={designName}
              onChange={(event) => setDesignName(event.target.value)}
              placeholder="Design name"
            />
            <button
              type="button"
              className="btn-primary shrink-0"
              disabled={busy}
              onClick={() => onCreateDesign(designName)}
            >
              {designs.length ? "New design" : "Create first design"}
            </button>
            {active && (
              <button
                type="button"
                className="btn-secondary shrink-0"
                disabled={busy}
                onClick={() => onDuplicateDesign(active.id, `${active.name} copy`)}
              >
                Duplicate
              </button>
            )}
          </div>

          {designs.length > 0 && (
            <DesignsAndAssignments
              designs={designs}
              active={active}
              onSelectDesign={onSelectDesign}
              editableRegions={editableRegions}
              materials={materials}
              assignmentMap={assignmentMap}
              onAssign={onAssign}
            />
          )}

          {active && !allAssigned && (
            <p className="mt-4 text-sm text-stone-600">
              Choose <strong>No material</strong> is not enough — pick paint, tiles, or another option
              for each row to unlock <strong>Continue</strong>.
            </p>
          )}
          {allAssigned && (
            <p className="mt-4 text-sm font-medium text-green-800">
              All regions assigned. Click Continue to build the preview.
            </p>
          )}
        </div>
      )}

      <div className="mt-8">
        <h3 className="text-sm font-semibold uppercase tracking-wide text-stone-500">
          Material catalogue (browse rates)
        </h3>
        <p className="mt-1 text-sm text-stone-600">
          Demo INR rates only. Use the dropdowns above to assign; edit rates here if you want
          different demo values.
        </p>

        <div className="mt-3 flex flex-wrap gap-2">
          {CATEGORIES.map((item) => (
            <button
              key={item.id || "all"}
              type="button"
              className={`rounded-full px-3 py-1 text-sm transition ${
                category === item.id ? "bg-orange-800 text-white" : "bg-stone-100 hover:bg-stone-200"
              }`}
              onClick={() => setCategory(item.id)}
            >
              {item.label}
            </button>
          ))}
        </div>

        <ul className="mt-4 grid gap-3 md:grid-cols-2">
          {visibleMaterials.map((material) => (
            <li key={material.id} className="rounded-xl border border-stone-200 bg-stone-50/50 p-3">
              <div className="flex gap-3">
                <img
                  src={apiAssetUrl(`/api/materials/${material.id}/swatch`)}
                  alt=""
                  className="h-14 w-14 rounded-lg object-cover ring-1 ring-stone-200"
                />
                <div>
                  <p className="font-medium">{material.name}</p>
                  <p className="text-sm text-stone-600">{material.description}</p>
                  <p className="mt-1 text-sm">
                    ₹{material.material_rate} / {material.unit === "tile" ? "sq ft" : material.unit} · labour ₹
                    {material.labour_rate}
                  </p>
                </div>
              </div>
              <button
                type="button"
                className="mt-2 text-sm font-medium text-orange-800 hover:underline"
                onClick={() => setEditingId(editingId === material.id ? "" : material.id)}
              >
                {editingId === material.id ? "Close rates" : "Edit demo rates"}
              </button>
              {editingId === material.id && (
                <form
                  className="mt-2 grid grid-cols-2 gap-2 text-sm"
                  onSubmit={(event) => {
                    event.preventDefault();
                    const form = event.target;
                    onUpdateMaterial(material.id, {
                      material_rate: Number(form.material_rate.value),
                      labour_rate: Number(form.labour_rate.value),
                      coverage: Number(form.coverage.value),
                      wastage: Number(form.wastage.value),
                      coats: Number(form.coats.value),
                    });
                  }}
                >
                  <label>
                    Material rate
                    <input
                      name="material_rate"
                      type="number"
                      step="0.01"
                      defaultValue={material.material_rate}
                      className="input-field mt-1"
                    />
                  </label>
                  <label>
                    Labour rate
                    <input
                      name="labour_rate"
                      type="number"
                      step="0.01"
                      defaultValue={material.labour_rate}
                      className="input-field mt-1"
                    />
                  </label>
                  <label>
                    Coverage
                    <input
                      name="coverage"
                      type="number"
                      step="0.01"
                      defaultValue={material.coverage}
                      className="input-field mt-1"
                    />
                  </label>
                  <label>
                    Wastage
                    <input
                      name="wastage"
                      type="number"
                      step="0.01"
                      defaultValue={material.wastage}
                      className="input-field mt-1"
                    />
                  </label>
                  <label>
                    Coats
                    <input
                      name="coats"
                      type="number"
                      defaultValue={material.coats}
                      className="input-field mt-1"
                    />
                  </label>
                  <button type="submit" className="btn-primary self-end">
                    Save rates
                  </button>
                </form>
              )}
            </li>
          ))}
        </ul>
      </div>

      {error && <p className="alert-error mt-4">{error}</p>}
    </section>
  );
}

function DesignsAndAssignments({
  designs,
  active,
  onSelectDesign,
  editableRegions,
  materials,
  assignmentMap,
  onAssign,
}) {
  return (
    <>
      <div className="mt-3 flex flex-wrap gap-2">
        {designs.map((design) => (
          <button
            key={design.id}
            type="button"
            className={`rounded-full px-3 py-1.5 text-sm font-medium transition ${
              design.id === active?.id
                ? "bg-stone-900 text-white shadow-sm"
                : "bg-stone-100 text-stone-800 hover:bg-stone-200"
            }`}
            onClick={() => onSelectDesign(design.id)}
          >
            {design.name}
          </button>
        ))}
      </div>

      {active && (
        <ul className="mt-4 divide-y divide-stone-100 rounded-xl border border-stone-200 bg-stone-50/80">
          {editableRegions.map((region) => {
            const choices = materials.filter((material) =>
              material.allowed_region_types.includes(region.region_type)
            );
            const hasAssignment = Boolean(assignmentMap[region.id]);
            return (
              <li
                key={region.id}
                className="flex flex-col gap-2 p-3 sm:flex-row sm:items-center sm:justify-between"
              >
                <div>
                  <span className="font-medium text-stone-900">{region.label}</span>
                  <span className="ml-2 text-xs text-stone-500">({region.region_type.replace("_", " ")})</span>
                </div>
                <select
                  className={`input-field max-w-md sm:w-72 ${
                    hasAssignment ? "border-green-300 bg-green-50/50" : "border-orange-300"
                  }`}
                  value={assignmentMap[region.id] || ""}
                  onChange={(event) => onAssign(active.id, region.id, event.target.value)}
                  aria-label={`Material for ${region.label}`}
                >
                  <option value="">— choose material —</option>
                  {choices.map((material) => (
                    <option key={material.id} value={material.id}>
                      {material.name}
                    </option>
                  ))}
                </select>
              </li>
            );
          })}
        </ul>
      )}
    </>
  );
}