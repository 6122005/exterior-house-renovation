import { useEffect, useMemo, useRef, useState } from "react";
import { Circle, Image as KonvaImage, Layer, Line, Stage } from "react-konva";
import { REGION_COLORS, REGION_TYPES, regionType } from "../constants/regions";

function flatPoints(points) {
  return points.flatMap((point) => [point.x, point.y]);
}

function clamp(value, min, max) {
  return Math.min(max, Math.max(min, value));
}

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

export default function RegionEditor({
  image,
  width,
  height,
  regions,
  busy,
  error,
  onCreate,
  onUpdate,
  onDelete,
}) {
  const containerRef = useRef(null);
  const stageRef = useRef(null);
  const [box, setBox] = useState({ w: 0, h: 0 });
  const [view, setView] = useState({ scale: 1, x: 0, y: 0 });
  const [toolType, setToolType] = useState("main_wall");
  const [label, setLabel] = useState("");
  const [drawing, setDrawing] = useState(false);
  const [draft, setDraft] = useState([]);
  const [selectedId, setSelectedId] = useState(null);
  const [selectedPoint, setSelectedPoint] = useState(null);
  const [dragPoints, setDragPoints] = useState(null);
  const [localError, setLocalError] = useState("");

  const selected = regions.find((region) => region.id === selectedId) || null;
  const tool = regionType(toolType);
  const fitScale = box.w && image ? Math.min(box.w / width, box.h / height) : 1;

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

  const ordered = useMemo(
    () => [...regions].sort((a, b) => a.sort_order - b.sort_order),
    [regions]
  );
  const surfaces = ordered.filter((region) => region.kind === "polygon" && !region.opening);
  const lines = ordered.filter((region) => region.kind === "polyline");
  const openings = ordered.filter((region) => region.opening);

  function pointsFor(region) {
    if (dragPoints && dragPoints.id === region.id) return dragPoints.points;
    return region.points;
  }

  function startDrawing() {
    setLocalError("");
    setDrawing(true);
    setDraft([]);
    setSelectedId(null);
    setSelectedPoint(null);
  }

  function cancelDrawing() {
    setDrawing(false);
    setDraft([]);
  }

  async function finishDrawing() {
    const needed = tool.kind === "polygon" ? 3 : 2;
    if (draft.length < needed) {
      setLocalError(
        tool.kind === "polygon"
          ? "Add at least 3 points around the area."
          : "Add at least 2 points for the line."
      );
      return;
    }
    setLocalError("");
    const saved = await onCreate({
      region_type: toolType,
      label: label.trim(),
      points: draft,
      confirmed: false,
    });
    if (saved) {
      setDrawing(false);
      setDraft([]);
      setLabel("");
      setSelectedId(saved.id);
    }
  }

  function addPoint(point) {
    if (point.x < 0 || point.y < 0 || point.x > width || point.y > height) return;
    if (tool.kind === "polygon" && draft.length >= 3) {
      const first = draft[0];
      const dx = (point.x - first.x) * view.scale;
      const dy = (point.y - first.y) * view.scale;
      if (Math.hypot(dx, dy) < 12) {
        finishDrawing();
        return;
      }
    }
    const last = draft[draft.length - 1];
    if (last) {
      const dx = (point.x - last.x) * view.scale;
      const dy = (point.y - last.y) * view.scale;
      if (Math.hypot(dx, dy) < 4) return;
    }
    setDraft((current) => [...current, { x: Math.round(point.x * 100) / 100, y: Math.round(point.y * 100) / 100 }]);
  }

  function handleStageClick(event) {
    const stage = stageRef.current;
    if (!stage) return;
    if (drawing) {
      const name = event.target.name();
      if (name === "photo" || event.target === stage) {
        const point = imagePoint(stage);
        if (point) addPoint(point);
      }
      return;
    }
    if (event.target === stage || event.target.name() === "photo") {
      setSelectedId(null);
      setSelectedPoint(null);
    }
  }

  function zoomBy(factor) {
    setView((current) => {
      const nextScale = clamp(current.scale * factor, fitScale * 0.5, fitScale * 10);
      const centerX = box.w / 2;
      const centerY = box.h / 2;
      const imageX = (centerX - current.x) / current.scale;
      const imageY = (centerY - current.y) / current.scale;
      return {
        scale: nextScale,
        x: centerX - imageX * nextScale,
        y: centerY - imageY * nextScale,
      };
    });
  }

  function handleWheel(event) {
    event.evt.preventDefault();
    const stage = stageRef.current;
    const pointer = stage.getPointerPosition();
    if (!pointer) return;
    setView((current) => {
      const factor = event.evt.deltaY > 0 ? 0.9 : 1.1;
      const nextScale = clamp(current.scale * factor, fitScale * 0.5, fitScale * 10);
      const imageX = (pointer.x - current.x) / current.scale;
      const imageY = (pointer.y - current.y) / current.scale;
      return {
        scale: nextScale,
        x: pointer.x - imageX * nextScale,
        y: pointer.y - imageY * nextScale,
      };
    });
  }

  async function savePointMove(region, index, x, y) {
    const next = pointsFor(region).map((point, pointIndex) =>
      pointIndex === index
        ? { x: clamp(x, 0, width), y: clamp(y, 0, height) }
        : point
    );
    setDragPoints(null);
    await onUpdate(region.id, { points: next });
  }

  async function deleteSelectedPoint() {
    if (!selected || selectedPoint == null) return;
    const minimum = selected.kind === "polygon" ? 3 : 2;
    if (selected.points.length <= minimum) {
      setLocalError("This shape already has the fewest points it can keep.");
      return;
    }
    const next = selected.points.filter((_, index) => index !== selectedPoint);
    setSelectedPoint(null);
    await onUpdate(selected.id, { points: next });
  }

  useEffect(() => {
    function onKey(event) {
      if (event.key === "Escape") cancelDrawing();
      if (event.key === "Enter" && drawing) finishDrawing();
      if (event.key === "Backspace" && drawing && draft.length) {
        event.preventDefault();
        setDraft((current) => current.slice(0, -1));
      }
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  });

  const sizeMismatch =
    image && (image.naturalWidth !== width || image.naturalHeight !== height);

  return (
    <section id="regions" className="panel">
      <h2 className="panel-title">2. Mark regions</h2>
      <p className="mt-1 text-sm text-stone-600">
        Choose a type, press Start marking, then click the photo. For a wall or window, click
        the first point again or press Finish. For a railing or roof edge, press Finish when
        the line is done. Windows and doors are openings. If two surfaces overlap, the one you
        draw later is the one that counts. You need at least one{" "}
        <strong>confirmed main wall</strong> (or balcony / railing) before materials in step 4.
      </p>

      {regions.length > 0 &&
        regions.every((region) => region.opening) && (
          <p className="mt-3 rounded-xl border border-amber-300 bg-amber-50 px-4 py-3 text-sm text-amber-950">
            Right now you only have <strong>openings</strong> (windows/doors). Add a{" "}
            <strong>main wall</strong> around the facade, finish the outline, then click{" "}
            <strong>Confirm outline</strong> on that region.
          </p>
        )}

      {sizeMismatch && (
        <p className="mt-3 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-900">
          The photo size does not match the saved project. Please upload it again.
        </p>
      )}

      <div className="mt-4 flex flex-col gap-4 lg:flex-row">
        <div className="min-w-0 flex-1">
          <div className="mb-2 flex flex-wrap gap-2">
            <button type="button" className="rounded-lg border border-stone-300 px-3 py-1 text-sm" onClick={() => zoomBy(1.2)}>
              Zoom in
            </button>
            <button type="button" className="rounded-lg border border-stone-300 px-3 py-1 text-sm" onClick={() => zoomBy(1 / 1.2)}>
              Zoom out
            </button>
            <button
              type="button"
              className="rounded-lg border border-stone-300 px-3 py-1 text-sm"
              onClick={() => box.w && setView(fitView(box, width, height))}
            >
              Fit photo
            </button>
          </div>
          <div ref={containerRef} className="canvas-frame h-[55vh] min-h-[320px] w-full overflow-hidden rounded-xl bg-stone-900">
            {box.w > 0 && image && (
              <Stage
                ref={stageRef}
                width={box.w}
                height={box.h}
                scaleX={view.scale}
                scaleY={view.scale}
                x={view.x}
                y={view.y}
                draggable={!drawing}
                dragDistance={4}
                onClick={handleStageClick}
                onTap={handleStageClick}
                onWheel={handleWheel}
                onDragEnd={(event) => {
                  if (event.target !== stageRef.current) return;
                  setView((current) => ({
                    ...current,
                    x: event.target.x(),
                    y: event.target.y(),
                  }));
                }}
              >
                <Layer>
                  <KonvaImage name="photo" image={image} width={width} height={height} />
                  {[...surfaces, ...lines, ...openings].map((region) => {
                    const color = REGION_COLORS[region.region_type];
                    const points = pointsFor(region);
                    const selectedShape = region.id === selectedId;
                    return (
                      <Line
                        key={region.id}
                        points={flatPoints(points)}
                        closed={region.kind === "polygon"}
                        stroke={color}
                        strokeWidth={selectedShape ? 3 : 2}
                        strokeScaleEnabled={false}
                        fill={region.kind === "polygon" ? `${color}40` : undefined}
                        dash={region.opening ? [8, 6] : undefined}
                        hitStrokeWidth={20}
                        listening={!drawing}
                        onClick={() => {
                          if (!drawing) {
                            setSelectedId(region.id);
                            setSelectedPoint(null);
                          }
                        }}
                        onTap={() => {
                          if (!drawing) {
                            setSelectedId(region.id);
                            setSelectedPoint(null);
                          }
                        }}
                      />
                    );
                  })}
                  {draft.length > 0 && (
                    <Line
                      points={flatPoints(draft)}
                      closed={false}
                      stroke="#ea580c"
                      strokeWidth={2}
                      strokeScaleEnabled={false}
                      dash={[6, 4]}
                    />
                  )}
                  {drawing &&
                    draft.map((point, index) => (
                      <Circle
                        key={`draft-${index}`}
                        x={point.x}
                        y={point.y}
                        radius={6 / view.scale}
                        fill="#fff7ed"
                        stroke="#ea580c"
                        strokeWidth={2 / view.scale}
                        onClick={() => {
                          if (tool.kind === "polygon" && index === 0 && draft.length >= 3) {
                            finishDrawing();
                          }
                        }}
                      />
                    ))}
                  {selected &&
                    !drawing &&
                    pointsFor(selected).map((point, index) => (
                      <Circle
                        key={`${selected.id}-${index}`}
                        x={point.x}
                        y={point.y}
                        radius={7 / view.scale}
                        fill={selectedPoint === index ? "#fef3c7" : "#ffffff"}
                        stroke={REGION_COLORS[selected.region_type]}
                        strokeWidth={2 / view.scale}
                        draggable
                        onClick={() => setSelectedPoint(index)}
                        onTap={() => setSelectedPoint(index)}
                        onDragMove={(event) => {
                          const next = pointsFor(selected).map((item, pointIndex) =>
                            pointIndex === index
                              ? {
                                  x: clamp(event.target.x(), 0, width),
                                  y: clamp(event.target.y(), 0, height),
                                }
                              : item
                          );
                          setDragPoints({ id: selected.id, points: next });
                        }}
                        onDragEnd={(event) => {
                          savePointMove(selected, index, event.target.x(), event.target.y());
                        }}
                      />
                    ))}
                </Layer>
              </Stage>
            )}
          </div>
        </div>

        <aside className="w-full space-y-4 lg:w-80">
          <div className="rounded-xl border border-stone-200 p-3">
            <label className="block text-sm font-medium" htmlFor="region-type">
              What are you marking?
            </label>
            <select
              id="region-type"
              className="mt-1 w-full rounded-lg border border-stone-300 px-3 py-2"
              value={toolType}
              disabled={drawing || busy}
              onChange={(event) => setToolType(event.target.value)}
            >
              {REGION_TYPES.map((item) => (
                <option key={item.id} value={item.id}>
                  {item.label}
                  {item.opening ? " (opening)" : item.kind === "polyline" ? " (line)" : ""}
                </option>
              ))}
            </select>
            <label className="mt-3 block text-sm font-medium" htmlFor="region-label">
              Name (optional)
            </label>
            <input
              id="region-label"
              className="mt-1 w-full rounded-lg border border-stone-300 px-3 py-2"
              value={label}
              disabled={drawing || busy}
              onChange={(event) => setLabel(event.target.value)}
              placeholder="Front wall"
            />
            {!drawing ? (
              <button
                type="button"
                className="btn-primary mt-3 w-full"
                disabled={busy}
                onClick={startDrawing}
              >
                Start marking
              </button>
            ) : (
              <div className="mt-3 space-y-2">
                <p className="text-sm text-stone-600">
                  {draft.length} point{draft.length === 1 ? "" : "s"} placed. Click the photo
                  to add more.
                </p>
                <button
                  type="button"
                  className="btn-primary w-full"
                  disabled={busy}
                  onClick={finishDrawing}
                >
                  Finish region
                </button>
                <button
                  type="button"
                  className="w-full rounded-lg border border-stone-300 px-4 py-2"
                  onClick={() => setDraft((current) => current.slice(0, -1))}
                  disabled={!draft.length}
                >
                  Undo last point
                </button>
                <button type="button" className="w-full rounded-lg border border-stone-300 px-4 py-2" onClick={cancelDrawing}>
                  Cancel
                </button>
              </div>
            )}
          </div>

          <div className="rounded-xl border border-stone-200 p-3">
            <h3 className="font-medium">Marked regions</h3>
            {regions.length === 0 ? (
              <p className="mt-2 text-sm text-stone-600">
                No regions yet. Choose Main wall, press Start marking, and click the corners of
                the wall.
              </p>
            ) : (
              <ul className="mt-2 space-y-2">
                {ordered.map((region) => (
                  <li key={region.id}>
                    <button
                      type="button"
                      className={`w-full rounded-lg border px-3 py-2 text-left text-sm ${
                        region.id === selectedId ? "border-orange-700 bg-orange-50" : "border-stone-200"
                      }`}
                      onClick={() => {
                        setSelectedId(region.id);
                        setSelectedPoint(null);
                        setDrawing(false);
                      }}
                    >
                      <span className="font-medium">{region.label}</span>
                      <span className="mt-1 block text-stone-600">
                        {regionType(region.region_type)?.label}
                        {region.confirmed ? " · Confirmed" : " · Not confirmed"}
                      </span>
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </div>

          {selected && (
            <div className="rounded-xl border border-stone-200 p-3">
              <h3 className="font-medium">Selected region</h3>
              <label className="mt-2 block text-sm" htmlFor="selected-label">
                Name
              </label>
              <input
                id="selected-label"
                key={`${selected.id}-${selected.label}`}
                className="mt-1 w-full rounded-lg border border-stone-300 px-3 py-2"
                defaultValue={selected.label}
                onBlur={(event) => {
                  const next = event.target.value.trim();
                  if (!next) {
                    event.target.value = selected.label;
                    return;
                  }
                  if (next !== selected.label) onUpdate(selected.id, { label: next });
                }}
              />
              <label className="mt-3 block text-sm" htmlFor="selected-type">
                Type
              </label>
              <select
                id="selected-type"
                className="mt-1 w-full rounded-lg border border-stone-300 px-3 py-2"
                value={selected.region_type}
                onChange={(event) => onUpdate(selected.id, { region_type: event.target.value })}
              >
                {REGION_TYPES.filter((item) => item.kind === selected.kind).map((item) => (
                  <option key={item.id} value={item.id}>
                    {item.label}
                  </option>
                ))}
              </select>
              <p className="mt-3 text-sm text-stone-600">
                {selected.opening
                  ? "This opening is cut out of the wall behind it."
                  : selected.kind === "polyline"
                    ? "Length in feet comes after you set a scale."
                    : selected.net_pixels != null
                      ? `Counted pixels: ${selected.net_pixels.toLocaleString()}. Shared pixels count once. Windows and doors are removed. Square feet come after you set a scale.`
                      : ""}
              </p>
              <p className="mt-2 text-sm text-stone-600">
                Drag a white point to move it. Select a point, then delete it if the shape still
                has enough points.
              </p>
              <div className="mt-3 flex flex-col gap-2">
                <button
                  type="button"
                  className="rounded-lg bg-stone-900 px-3 py-2 text-sm text-white"
                  onClick={() => onUpdate(selected.id, { confirmed: !selected.confirmed })}
                >
                  {selected.confirmed ? "Mark as not confirmed" : "Confirm outline"}
                </button>
                <button
                  type="button"
                  className="rounded-lg border border-stone-300 px-3 py-2 text-sm"
                  onClick={deleteSelectedPoint}
                  disabled={selectedPoint == null}
                >
                  Delete selected point
                </button>
                <button
                  type="button"
                  className="rounded-lg border border-red-300 px-3 py-2 text-sm text-red-800"
                  onClick={() => {
                    if (window.confirm(`Delete ${selected.label}?`)) {
                      onDelete(selected.id);
                      setSelectedId(null);
                    }
                  }}
                >
                  Delete region
                </button>
              </div>
            </div>
          )}

          {(localError || error) && (
            <p className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-900">
              {localError || error}
            </p>
          )}
        </aside>
      </div>
    </section>
  );
}
