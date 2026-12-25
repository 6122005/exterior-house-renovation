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
    <section id="photo" className="rounded-2xl border border-stone-200 bg-white p-4 shadow-sm">
      <h2 className="text-lg font-semibold">1. Upload a photo</h2>
      <p className="mt-1 text-sm text-stone-600">
        Use a straight-on photo of the outside of the house. JPG or PNG, at least 640 × 480
        pixels, up to 10 MB. Dark, washed-out, or very blurry photos are rejected.
      </p>

      <div
        className={`mt-4 rounded-xl border-2 border-dashed p-4 ${
          dragOver ? "border-orange-700 bg-orange-50" : "border-stone-300 bg-stone-50"
        }`}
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
            className="mx-auto max-h-[420px] w-full rounded-lg object-contain"
          />
        ) : (
          <p className="py-10 text-center text-stone-600">
            Drag a photo here, or choose a file.
          </p>
        )}
      </div>

      <div className="mt-4 flex flex-wrap items-center gap-3">
        <button
          type="button"
          className="rounded-lg bg-orange-800 px-4 py-2 text-white hover:bg-orange-900 disabled:opacity-50"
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
          <span className="text-sm text-stone-600">
            {progress < 100 ? `Uploading ${progress}%` : "Checking the photo…"}
          </span>
        )}
      </div>

      {project.has_image && (
        <p className="mt-3 text-sm text-stone-600">
          Working copy: {project.image_width} × {project.image_height} pixels
          {project.original_filename ? ` · original file ${project.original_filename}` : ""}.
          Regions are stored in these pixels, not in screen pixels.
        </p>
      )}

      {(localError || error) && (
        <p className="mt-3 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-900">
          {localError || error}
        </p>
      )}
    </section>
  );
}
