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
    <section className="panel">
      <h2 className="panel-title">5. Preview the redesign</h2>
      <p className="panel-lead">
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
          className="btn-primary mt-3"
          disabled={busy}
          onClick={() => onPreview(design.id)}
        >
          {busy ? "Creating preview…" : design.has_preview ? "Regenerate preview" : "Create preview"}
        </button>
      )}
      {design?.has_preview && !afterUrl && (
        <p className="mt-4 rounded-xl bg-stone-100 px-4 py-3 text-sm text-stone-700">
          Loading preview image… wait a moment after creating it.
        </p>
      )}
      {beforeUrl && afterUrl && (
        <div className="mt-4">
          <p className="mb-2 text-sm font-medium text-stone-800">Before / after — drag the divider</p>
          <BeforeAfterSlider beforeUrl={beforeUrl} afterUrl={afterUrl} />
        </div>
      )}
      {design?.has_preview && beforeUrl && !afterUrl && !busy && (
        <p className="alert-error mt-3">
          Preview file did not load. Click Regenerate preview or check that the backend is running.
        </p>
      )}
      {error && <p className="mt-3 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-900">{error}</p>}
    </section>
  );
}
