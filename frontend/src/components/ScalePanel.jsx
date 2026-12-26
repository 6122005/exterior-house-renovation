import { useEffect, useRef, useState } from "react";
import { Circle, Image as KonvaImage, Layer, Line, Stage } from "react-konva";

function fitView(box, imageWidth, imageHeight) {
  const scale = Math.min(box.w / imageWidth, box.h / imageHeight);
  return {
    scale,
    x: (box.w - imageWidth * scale) / 2,
    y: (box.h - imageHeight * scale) / 2,
  };
}

function imagePoint(stage) {
  const pointer = stage.getPointerPosition();
  if (!pointer) return null;
  const transform = stage.getAbsoluteTransform().copy();
  transform.invert();
  return transform.point(pointer);
}

export default function ScalePanel({
  image,
  width,
  height,
  regions,
  measurements,
  busy,
  error,
  onSaveReference,
  onSaveDoor,
  onManual,
}) {
  const containerRef = useRef(null);
  const [box, setBox] = useState({ w: 0, h: 0 });
  const [view, setView] = useState({ scale: 1, x: 0, y: 0 });
  const [points, setPoints] = useState(measurements?.scale_points || []);
  const [feet, setFeet] = useState(measurements?.scale_reference_feet || "");
  const [doorId, setDoorId] = useState(measurements?.scale_door_region_id || "");
  const doors = regions.filter((region) => region.region_type === "door");

  useEffect(() => {
    const element = containerRef.current;
    if (!element) return undefined;
    const observer = new ResizeObserver(() => {
      setBox({ w: element.clientWidth, h: element.clientHeight });
    });
    observer.observe(element);
    setBox({ w: element.clientWidth, h: element.clientHeight });
    return () => observer.disconnect();
  }, []);

  useEffect(() => {
    if (!box.w || !image) return;
    setView(fitView(box, width, height));
  }, [box.w, box.h, image, width, height]);

  useEffect(() => {
    setPoints(measurements?.scale_points || []);
    setFeet(measurements?.scale_reference_feet || "");
    setDoorId(measurements?.scale_door_region_id || "");
  }, [measurements]);

  function handleClick(event) {
    const stage = event.target.getStage();
    const point = imagePoint(stage);
    if (!point) return;
    if (point.x < 0 || point.y < 0 || point.x > width || point.y > height) return;
    setPoints((current) => {
      if (current.length >= 2) return [{ x: point.x, y: point.y }];
      return [...current, { x: point.x, y: point.y }];
    });
  }

  return (
    <section className="panel">
      <h2 className="panel-title">3. Set the scale</h2>
      <p className="panel-lead">
        Tell the app how big the photo is in real life, so areas become sq ft. Example: click
        both ends of the house width, then type how many feet wide the house really is.
      </p>
      <ol className="mt-3 list-decimal space-y-1 rounded-xl border border-stone-200 bg-stone-50 px-5 py-3 text-sm text-stone-800">
        <li>Click <strong>two points</strong> on the photo (e.g. left and right of the facade).</li>
        <li>Type <strong>Real length in feet</strong> for that line (not the whole wall area).</li>
        <li>Click <strong>Save reference line</strong>.</li>
      </ol>
      <p className="mt-3 rounded-lg border border-amber-200 bg-amber-50 px-3 py-2 text-sm text-amber-950">
        {measurements?.warning ||
          "These measurements come from one photo. Perspective and depth make them approximate."}
      </p>

      <div className="mt-4 grid gap-4 lg:grid-cols-[1fr_280px]">
        <div
          ref={containerRef}
          className="canvas-frame h-[45vh] min-h-[280px] overflow-hidden rounded-xl bg-stone-900"
        >
          {box.w > 0 && image && (
            <Stage
              width={box.w}
              height={box.h}
              scaleX={view.scale}
              scaleY={view.scale}
              x={view.x}
              y={view.y}
              onClick={handleClick}
              onTap={handleClick}
            >
              <Layer>
                <KonvaImage image={image} width={width} height={height} />
                {points.length === 2 && (
                  <Line
                    points={[points[0].x, points[0].y, points[1].x, points[1].y]}
                    stroke="#f97316"
                    strokeWidth={3}
                    strokeScaleEnabled={false}
                  />
                )}
                {points.map((point, index) => (
                  <Circle
                    key={index}
                    x={point.x}
                    y={point.y}
                    radius={6 / view.scale}
                    fill="#fff7ed"
                    stroke="#ea580c"
                    strokeWidth={2 / view.scale}
                  />
                ))}
              </Layer>
            </Stage>
          )}
        </div>

        <div className="space-y-3">
          <p className="text-sm text-stone-600">
            Click two points on the photo. {points.length}/2 points placed.
          </p>
          <label className="block text-sm font-medium" htmlFor="real-feet">
            Real length in feet
          </label>
          <input
            id="real-feet"
            type="number"
            min="0.1"
            step="0.1"
            className="input-field"
            value={feet}
            onChange={(event) => setFeet(event.target.value)}
          />
          <button
            type="button"
            className="btn-primary w-full disabled:opacity-50"
            disabled={busy || points.length !== 2 || !feet}
            onClick={() =>
              onSaveReference({
                method: "reference",
                real_length_feet: Number(feet),
                points,
              })
            }
          >
            Save reference line
          </button>

          <div className="border-t border-stone-200 pt-3">
            <label className="block text-sm font-medium" htmlFor="door-scale">
              Or use a door, assumed width 3 ft
            </label>
            <select
              id="door-scale"
              className="mt-1 w-full rounded-lg border border-stone-300 px-3 py-2"
              value={doorId}
              onChange={(event) => setDoorId(event.target.value)}
            >
              <option value="">Choose a marked door</option>
              {doors.map((door) => (
                <option key={door.id} value={door.id}>
                  {door.label}
                </option>
              ))}
            </select>
            <button
              type="button"
              className="mt-2 w-full rounded-lg border border-stone-300 px-4 py-2 disabled:opacity-50"
              disabled={busy || !doorId}
              onClick={() => onSaveDoor({ method: "door_assumption", door_region_id: doorId })}
            >
              Use 3 ft door assumption
            </button>
            {doors.length === 0 && (
              <p className="mt-2 text-sm text-stone-600">Mark a door in the region step first.</p>
            )}
          </div>

          {measurements?.scale_label && (
            <p className="text-sm text-stone-700">
              Current scale: {measurements.scale_label}
              {measurements.scale_method === "door_assumption" ? " (door assumed to be 3 ft wide)" : ""}
            </p>
          )}
        </div>
      </div>

      <div className="mt-4 overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead>
            <tr className="border-b border-stone-200">
              <th className="py-2">Region</th>
              <th>Estimate</th>
              <th>Label</th>
              <th>Manual override</th>
            </tr>
          </thead>
          <tbody>
            {(measurements?.regions || []).map((item) => (
              <tr key={item.region_id} className="border-b border-stone-100">
                <td className="py-2">{item.label}</td>
                <td>
                  {item.value == null ? "—" : `${item.value} ${item.unit}`}
                </td>
                <td>{item.source}</td>
                <td>
                  {item.unit ? (
                    <form
                      className="flex gap-2"
                      onSubmit={(event) => {
                        event.preventDefault();
                        const value = Number(event.target.elements.manual.value);
                        onManual(item.region_id, value);
                      }}
                    >
                      <input
                        name="manual"
                        type="number"
                        min="0.1"
                        step="0.1"
                        defaultValue={item.manual_value || ""}
                        key={`${item.region_id}-${item.manual_value || ""}`}
                        className="w-24 rounded border border-stone-300 px-2 py-1"
                      />
                      <button type="submit" className="text-orange-800">
                        Save
                      </button>
                    </form>
                  ) : (
                    "—"
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {error && <p className="mt-3 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-900">{error}</p>}
    </section>
  );
}
