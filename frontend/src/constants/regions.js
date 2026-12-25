// Keep this list in sync with backend/app/constants.py
export const REGION_TYPES = [
  { id: "main_wall", label: "Main wall", kind: "polygon", opening: false },
  { id: "balcony", label: "Balcony", kind: "polygon", opening: false },
  { id: "pillar", label: "Pillar", kind: "polygon", opening: false },
  { id: "parapet", label: "Parapet", kind: "polygon", opening: false },
  { id: "gate", label: "Gate", kind: "polygon", opening: false },
  { id: "window", label: "Window", kind: "polygon", opening: true },
  { id: "door", label: "Door", kind: "polygon", opening: true },
  { id: "railing", label: "Railing", kind: "polyline", opening: false },
  { id: "roof_edge", label: "Roof edge", kind: "polyline", opening: false },
];

export const REGION_COLORS = {
  main_wall: "#c2410c",
  balcony: "#0369a1",
  pillar: "#7c3aed",
  parapet: "#0f766e",
  gate: "#a16207",
  window: "#0284c7",
  door: "#9f1239",
  railing: "#334155",
  roof_edge: "#b45309",
};

export function regionType(id) {
  return REGION_TYPES.find((item) => item.id === id);
}
