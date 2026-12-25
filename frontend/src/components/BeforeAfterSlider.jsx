import { useState } from "react";

export default function BeforeAfterSlider({ beforeUrl, afterUrl }) {
  const [position, setPosition] = useState(50);

  return (
    <div>
      <p className="mb-2 text-sm font-medium">Conceptual preview</p>
      <div className="relative overflow-hidden rounded-xl bg-stone-900">
        <img src={beforeUrl} alt="Original house photo" className="block w-full" />
        <img
          src={afterUrl}
          alt="Redesigned house photo"
          className="absolute inset-0 h-full w-full object-fill"
          style={{ clipPath: `inset(0 ${100 - position}% 0 0)` }}
        />
        <input
          type="range"
          min="0"
          max="100"
          value={position}
          onChange={(event) => setPosition(Number(event.target.value))}
          className="absolute bottom-3 left-1/2 w-2/3 -translate-x-1/2"
          aria-label="Before and after slider"
        />
      </div>
      <p className="mt-2 text-sm text-stone-600">
        The left side is the redesigned photo. The right side is the original. This is a
        conceptual preview, not a finished construction drawing.
      </p>
    </div>
  );
}
