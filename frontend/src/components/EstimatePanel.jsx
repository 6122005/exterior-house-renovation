import { useState } from "react";

function formatMoney(value) {
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 2,
  }).format(value);
}

export default function EstimatePanel({
  design,
  estimate,
  busy,
  error,
  onCalculate,
  onUpdateRates,
  onDownloadPdf,
}) {
  const [editingRegion, setEditingRegion] = useState("");

  if (!design) {
    return (
      <section className="rounded-2xl border border-stone-200 bg-white p-4 shadow-sm">
        <h2 className="text-lg font-semibold">6. Cost estimate</h2>
        <p className="mt-2 text-sm text-stone-600">Create a design and assign materials first.</p>
      </section>
    );
  }

  return (
    <section className="rounded-2xl border border-stone-200 bg-white p-4 shadow-sm">
      <h2 className="text-lg font-semibold">6. Cost estimate</h2>
      <p className="mt-1 text-sm text-stone-600">
        Quantities and costs use the saved measurements and the rates frozen on this design. Demo rates
        in INR, not market quotations.
      </p>
      <div className="mt-3 flex flex-wrap gap-2">
        <button
          type="button"
          className="rounded-lg bg-orange-800 px-4 py-2 text-white disabled:opacity-50"
          disabled={busy || !design.assignments?.length}
          onClick={() => onCalculate(design.id)}
        >
          {busy ? "Calculating…" : "Calculate estimate"}
        </button>
        {estimate && (
          <button
            type="button"
            className="rounded-lg border border-stone-300 px-4 py-2 disabled:opacity-50"
            disabled={busy}
            onClick={() => onDownloadPdf(design.id)}
          >
            Download PDF
          </button>
        )}
      </div>

      {estimate && (
        <div className="mt-4 space-y-4">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-stone-200">
                  <th className="py-2">Region</th>
                  <th>Measure</th>
                  <th>Qty</th>
                  <th>Material</th>
                  <th>Labour</th>
                  <th>Total</th>
                  <th>Rates</th>
                </tr>
              </thead>
              <tbody>
                {estimate.lines.map((line) => (
                  <tr key={line.region_id} className="border-b border-stone-100 align-top">
                    <td className="py-2">{line.region_label}</td>
                    <td>
                      {line.measurement_value} {line.measurement_unit}
                      <p className="text-xs text-stone-500">{line.measurement_source}</p>
                    </td>
                    <td>
                      {line.quantity} {line.quantity_unit}
                    </td>
                    <td>{formatMoney(line.material_cost)}</td>
                    <td>{formatMoney(line.labour_cost)}</td>
                    <td>{formatMoney(line.line_total)}</td>
                    <td>
                      <button
                        type="button"
                        className="text-orange-800"
                        onClick={() =>
                          setEditingRegion(editingRegion === line.region_id ? "" : line.region_id)
                        }
                      >
                        {editingRegion === line.region_id ? "Close" : "Edit"}
                      </button>
                      {editingRegion === line.region_id && (
                        <form
                          className="mt-2 grid grid-cols-2 gap-1 text-xs"
                          onSubmit={(event) => {
                            event.preventDefault();
                            const form = event.target;
                            onUpdateRates(design.id, line.region_id, {
                              material_rate: Number(form.material_rate.value),
                              labour_rate: Number(form.labour_rate.value),
                              coverage: Number(form.coverage.value),
                              wastage: Number(form.wastage.value),
                              coats: Number(form.coats.value),
                            });
                            setEditingRegion("");
                          }}
                        >
                          <label>
                            Material
                            <input
                              name="material_rate"
                              type="number"
                              step="0.01"
                              defaultValue={line.material_rate}
                              className="mt-1 w-full rounded border px-1 py-0.5"
                            />
                          </label>
                          <label>
                            Labour
                            <input
                              name="labour_rate"
                              type="number"
                              step="0.01"
                              defaultValue={line.labour_rate}
                              className="mt-1 w-full rounded border px-1 py-0.5"
                            />
                          </label>
                          <label>
                            Coverage
                            <input
                              name="coverage"
                              type="number"
                              step="0.01"
                              defaultValue={line.coverage}
                              className="mt-1 w-full rounded border px-1 py-0.5"
                            />
                          </label>
                          <label>
                            Wastage
                            <input
                              name="wastage"
                              type="number"
                              step="0.01"
                              defaultValue={line.wastage}
                              className="mt-1 w-full rounded border px-1 py-0.5"
                            />
                          </label>
                          <label>
                            Coats
                            <input
                              name="coats"
                              type="number"
                              defaultValue={line.coats}
                              className="mt-1 w-full rounded border px-1 py-0.5"
                            />
                          </label>
                          <button type="submit" className="self-end rounded bg-orange-800 px-2 py-1 text-white">
                            Recalculate
                          </button>
                        </form>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="grid gap-2 sm:grid-cols-2">
            <div className="rounded-lg bg-stone-50 p-3 text-sm">
              <p className="font-medium">By category</p>
              <ul className="mt-2 space-y-1">
                {estimate.by_category.map((item) => (
                  <li key={item.category} className="flex justify-between">
                    <span>{item.category}</span>
                    <span>{formatMoney(item.total)}</span>
                  </li>
                ))}
              </ul>
            </div>
            <div className="rounded-lg bg-stone-50 p-3 text-sm">
              <p className="flex justify-between">
                <span>Material subtotal</span>
                <span>{formatMoney(estimate.material_total)}</span>
              </p>
              <p className="mt-1 flex justify-between">
                <span>Labour subtotal</span>
                <span>{formatMoney(estimate.labour_total)}</span>
              </p>
              <p className="mt-3 flex justify-between text-base font-semibold">
                <span>Grand total</span>
                <span>{formatMoney(estimate.grand_total)}</span>
              </p>
            </div>
          </div>
        </div>
      )}
      {error && (
        <p className="mt-3 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-900">
          {error}
        </p>
      )}
    </section>
  );
}