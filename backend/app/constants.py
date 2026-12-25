# Region types the homeowner can mark on a photo.
# kind "polygon" is an area. kind "polyline" is a length (railing, roof edge).
# Openings are cut out of surfaces when pixels are counted.
# Keep this list in sync with frontend/src/constants/regions.js.

REGION_TYPE_LIST = [
    {"id": "main_wall", "label": "Main wall", "kind": "polygon", "opening": False},
    {"id": "balcony", "label": "Balcony", "kind": "polygon", "opening": False},
    {"id": "pillar", "label": "Pillar", "kind": "polygon", "opening": False},
    {"id": "parapet", "label": "Parapet", "kind": "polygon", "opening": False},
    {"id": "gate", "label": "Gate", "kind": "polygon", "opening": False},
    {"id": "window", "label": "Window", "kind": "polygon", "opening": True},
    {"id": "door", "label": "Door", "kind": "polygon", "opening": True},
    {"id": "railing", "label": "Railing", "kind": "polyline", "opening": False},
    {"id": "roof_edge", "label": "Roof edge", "kind": "polyline", "opening": False},
]

REGION_TYPES = {item["id"]: item for item in REGION_TYPE_LIST}

MAX_REGIONS_PER_PROJECT = 40
MAX_POINTS = 200
MAX_LABEL_LENGTH = 60
MAX_PROJECT_NAME_LENGTH = 80
