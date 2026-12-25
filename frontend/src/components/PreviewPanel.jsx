import BeforeAfterSlider from "./BeforeAfterSlider.jsx";

export default function PreviewPanel({
  design,
  beforeUrl,
  afterUrl,
  busy,
  error,
  previewEngine,
  onPreview,
}) {
  return (
    <section className="rounded-2xl border border-stone-200 bg-white p-4 shadow-sm">
      <h2 className="text-lg font-semibold">5. Preview the redesign</h2>
      <p className="mt-1 text-sm text-stone-600">
        Conceptual preview only — not a building permit drawing. Materials paint inside your
        regions; windows and doors stay as they are. Light and shadow from the photo are kept.
        {previewEngine === "ai"
          ? " This image used optional AI enhancement."
          : " Without an AI key, OpenCV builds the overlay."}
      </p>
      {!design ? (
        <p className="mt-3 text-sm text-stone-600">Create a design and assign materials first.</p>
      ) : (
        <button
          type="button"
          className="mt-3 rounded-lg bg-orange-800 px-4 py-2 text-white disabled:opacity-50"
          disabled={busy}
          onClick={() => onPreview(design.id)}
        >
          {busy ? "Creating preview…" : "Create preview"}
        </button>
      )}
      {beforeUrl && afterUrl && (
        <div className="mt-4">
          <BeforeAfterSlider beforeUrl={beforeUrl} afterUrl={afterUrl} />
        </div>
      )}
      {error && <p className="mt-3 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-900">{error}</p>}
    </section>
  );
}
