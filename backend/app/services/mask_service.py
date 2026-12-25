import numpy as np

from app.constants import REGION_TYPES


def _pairs(points) -> list[tuple[float, float]]:
    cleaned = []
    for point in points:
        if isinstance(point, dict):
            cleaned.append((float(point["x"]), float(point["y"])))
        else:
            cleaned.append((float(point[0]), float(point[1])))
    return cleaned


def rasterize_polygon(width: int, height: int, points) -> np.ndarray:
    """White pixels (255) are inside the polygon. Coordinates are image pixels."""
    mask = np.zeros((height, width), dtype=np.uint8)
    pairs = _pairs(points)
    if width <= 0 or height <= 0 or len(pairs) < 3:
        return mask
    contour = np.round(np.array(pairs, dtype=np.float32)).astype(np.int32)
    import cv2

    cv2.fillPoly(mask, [contour], 255)
    return mask


def surface_masks(width: int, height: int, regions: list[dict]) -> dict[str, np.ndarray]:
    """Return the paintable mask for each surface after overlap and openings."""
    ordered = sorted(regions, key=lambda region: (region["sort_order"], region["id"]))
    surfaces = []
    openings = []
    for region in ordered:
        info = REGION_TYPES[region["region_type"]]
        if info["kind"] != "polygon":
            continue
        if info["opening"]:
            openings.append(region)
        else:
            surfaces.append(region)

    owned = {
        region["id"]: np.zeros((height, width), dtype=np.uint8) for region in surfaces
    }
    for region in surfaces:
        polygon = rasterize_polygon(width, height, region["points"]) > 0
        for other_id, other_mask in owned.items():
            if other_id != region["id"]:
                other_mask[polygon] = 0
        owned[region["id"]][polygon] = 255

    for opening in openings:
        hole = rasterize_polygon(width, height, opening["points"]) > 0
        for surface_mask in owned.values():
            surface_mask[hole] = 0
    return owned


def opening_mask(width: int, height: int, regions: list[dict]) -> np.ndarray:
    mask = np.zeros((height, width), dtype=np.uint8)
    for region in regions:
        info = REGION_TYPES[region["region_type"]]
        if info["kind"] == "polygon" and info["opening"]:
            mask = np.maximum(mask, rasterize_polygon(width, height, region["points"]))
    return mask


def net_pixel_counts(width: int, height: int, regions: list[dict]) -> dict[str, int | None]:
    """Count paintable pixels for each region.

    Surfaces that overlap share no pixels: the one drawn later (higher
    sort_order) keeps the overlap. Windows and doors are openings, so their
    pixels are removed from every surface. Lines are not areas.
    """
    owned = surface_masks(width, height, regions)
    counts: dict[str, int | None] = {}
    for region in regions:
        info = REGION_TYPES[region["region_type"]]
        if info["kind"] == "polygon" and not info["opening"]:
            counts[region["id"]] = int(np.count_nonzero(owned[region["id"]]))
        else:
            counts[region["id"]] = None
    return counts
