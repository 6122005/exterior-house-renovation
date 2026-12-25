import { useMemo, useState } from "react";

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

  const visibleMaterials = category
    ? materials.filter((material) => material.category === category)
    : materials;

  function changeCategory(next) {
    setCategory(next);
  }

  return (
    <section className="rounded-2xl border border-stone-200 bg-white p-4 shadow-sm">
      <h2 className="text-lg font-semibold">4. Choose materials</h2>
      <p className="mt-1 text-sm text-stone-600">
        These are demo rates in INR, not market quotations. Assign a material to each region.
        You can keep more than one design and switch between them.
      </p>

      <div className="mt-4 flex flex-wrap gap-2">
        {CATEGORIES.map((item) => (
          <button
            key={item.id || "all"}
            type="button"
            className={`rounded-full px-3 py-1 text-sm ${
              category === item.id ? "bg-orange-800 text-white" : "bg-stone-100"
            }`}
            onClick={() => changeCategory(item.id)}
          >
            {item.label}
          </button>
        ))}
      </div>

      <ul className="mt-4 grid gap-3 md:grid-cols-2">
        {visibleMaterials.map((material) => (
          <li key={material.id} className="rounded-xl border border-stone-200 p-3">
            <div className="flex gap-3">
              <img
                src={`/api/materials/${material.id}/swatch`}
                alt=""
                className="h-14 w-14 rounded-lg object-cover"
              />
              <div>
                <p className="font-medium">{material.name}</p>
                <p className="text-sm text-stone-600">{material.description}</p>
                <p className="mt-1 text-sm">
                  ₹{material.material_rate} / {material.unit === "tile" ? "sq ft" : material.unit} · labour ₹{material.labour_rate}
                </p>
              </div>
            </div>
            <button
              type="button"
              className="mt-2 text-sm text-orange-800"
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
                  <input name="material_rate" type="number" step="0.01" defaultValue={material.material_rate} className="mt-1 w-full rounded border px-2 py-1" />
                </label>
                <label>
                  Labour rate
                  <input name="labour_rate" type="number" step="0.01" defaultValue={material.labour_rate} className="mt-1 w-full rounded border px-2 py-1" />
                </label>
                <label>
                  Coverage
                  <input name="coverage" type="number" step="0.01" defaultValue={material.coverage} className="mt-1 w-full rounded border px-2 py-1" />
                </label>
                <label>
                  Wastage
                  <input name="wastage" type="number" step="0.01" defaultValue={material.wastage} className="mt-1 w-full rounded border px-2 py-1" />
                </label>
                <label>
                  Coats
                  <input name="coats" type="number" defaultValue={material.coats} className="mt-1 w-full rounded border px-2 py-1" />
                </label>
                <button type="submit" className="self-end rounded bg-orange-800 px-3 py-1 text-white">
                  Save rates
                </button>
              </form>
            )}
          </li>
        ))}
      </ul>

      <div className="mt-6 border-t border-stone-200 pt-4">
        <h3 className="font-medium">Designs</h3>
        <div className="mt-2 flex flex-col gap-2 sm:flex-row">
          <input
            className="rounded-lg border border-stone-300 px-3 py-2"
            value={designName}
            onChange={(event) => setDesignName(event.target.value)}
          />
          <button
            type="button"
            className="rounded-lg bg-orange-800 px-4 py-2 text-white disabled:opacity-50"
            disabled={busy}
            onClick={() => onCreateDesign(designName)}
          >
            New design
          </button>
          {active && (
            <button
              type="button"
              className="rounded-lg border border-stone-300 px-4 py-2"
              disabled={busy}
              onClick={() => onDuplicateDesign(active.id, `${active.name} copy`)}
            >
              Duplicate current design
            </button>
          )}
        </div>
        <div className="mt-3 flex flex-wrap gap-2">
          {designs.map((design) => (
            <button
              key={design.id}
              type="button"
              className={`rounded-full px-3 py-1 text-sm ${
                design.id === active?.id ? "bg-stone-900 text-white" : "bg-stone-100"
              }`}
              onClick={() => onSelectDesign(design.id)}
            >
              {design.name}
            </button>
          ))}
        </div>

        {active ? (
          <ul className="mt-4 space-y-2">
            {editableRegions.map((region) => {
              const choices = materials.filter((material) =>
                material.allowed_region_types.includes(region.region_type)
              );
              return (
                <li key={region.id} className="flex flex-col gap-1 sm:flex-row sm:items-center">
                  <span className="sm:w-48">{region.label}</span>
                  <select
                    className="rounded-lg border border-stone-300 px-3 py-2"
                    value={assignmentMap[region.id] || ""}
                    onChange={(event) => onAssign(active.id, region.id, event.target.value)}
                  >
                    <option value="">No material</option>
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
        ) : (
          <p className="mt-3 text-sm text-stone-600">Create a design, then assign materials.</p>
        )}
        {editableRegions.length === 0 && (
          <p className="mt-3 text-sm text-stone-600">Mark a wall or railing before choosing materials.</p>
        )}
      </div>
      {error && <p className="mt-3 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-900">{error}</p>}
    </section>
  );
}
