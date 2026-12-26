import { useRef, useState } from "react";

const MAX_BYTES = 10 * 1024 * 1024;

function isAllowedFile(file) {
  const name = file.name.toLowerCase();
  const byName = name.endsWith(".jpg") || name.endsWith(".jpeg") || name.endsWith(".png");
  const byType = file.type === "image/jpeg" || file.type === "image/png" || file.type === "";
  return byName && byType;
}

export default function PhotoUploader({
  project,
  imageUrl,
  uploading,
  progress,
  error,
  onFile,
}) {
  const inputRef = useRef(null);
  const [dragOver, setDragOver] = useState(false);
  const [localError, setLocalError] = useState("");

  function chooseFile(file) {
    setLocalError("");
    if (!file) return;
    if (!isAllowedFile(file)) {
      setLocalError("Please upload a JPG or PNG image.");
      return;
    }
    if (file.size > MAX_BYTES) {
      setLocalError("Image must be 10 MB or smaller.");
      return;
    }
    onFile(file);
  }

  return (
    <section id="photo" className="panel">
      <h2 className="panel-title">1. Upload a photo</h2>
      <p className="panel-lead">
        Upload a <strong>clear, straight-on photo of the front or side exterior</strong> of a
        residential building. JPG or PNG, at least 640 × 480 pixels, up to 10 MB.
      </p>
      <p className="mt-2 text-sm text-stone-500">
        We check file type, size, darkness, glare, and blur. If something fails, you will see the
        reason below.
      </p>

      <div
        className={`drop-zone mt-5 p-4 ${dragOver ? "drop-zone-active" : ""}`}
        onDragOver={(event) => {
          event.preventDefault();
          setDragOver(true);
        }}
        onDragLeave={() => setDragOver(false)}
        onDrop={(event) => {
          event.preventDefault();
          setDragOver(false);
          chooseFile(event.dataTransfer.files[0]);
        }}
      >
        {imageUrl ? (
          <img
            src={imageUrl}
            alt="House photo used for marking"
            className="mx-auto max-h-[420px] w-full rounded-xl object-contain shadow-inner"
          />
        ) : (
          <div className="py-12 text-center">
            <p className="text-4xl opacity-40" aria-hidden>
              📷
            </p>
            <p className="mt-2 font-medium text-stone-700">Drag a photo here</p>
            <p className="text-sm text-stone-500">or use the button below</p>
          </div>
        )}
      </div>

      <div className="mt-4 flex flex-wrap items-center gap-3">
        <button
          type="button"
          className="btn-primary"
          disabled={uploading}
          onClick={() => inputRef.current?.click()}
        >
          {project.has_image ? "Replace photo" : "Choose photo"}
        </button>
        <input
          ref={inputRef}
          type="file"
          accept="image/jpeg,image/png,.jpg,.jpeg,.png"
          className="hidden"
          onChange={(event) => {
            chooseFile(event.target.files[0]);
            event.target.value = "";
          }}
        />
        {uploading && (
          <div className="flex min-w-[140px] flex-col gap-1">
            <span className="text-xs font-medium text-stone-600">
              {progress < 100 ? `Uploading ${progress}%` : "Checking quality…"}
            </span>
            <span className="h-1.5 overflow-hidden rounded-full bg-stone-200">
              <span
                className="block h-full rounded-full bg-orange-600 transition-all"
                style={{ width: `${Math.max(progress, 8)}%` }}
              />
            </span>
          </div>
        )}
      </div>

      {project.has_image && (
        <p className="mt-4 rounded-lg bg-stone-50 px-3 py-2 text-sm text-stone-600">
          Working copy: {project.image_width} × {project.image_height} px
          {project.original_filename ? ` · ${project.original_filename}` : ""}
        </p>
      )}

      {(localError || error) && (
        <p className="alert-error mt-4" role="alert">
          {localError || error}
        </p>
      )}
    </section>
  );
}