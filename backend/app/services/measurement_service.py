import math

from app.constants import REGION_TYPES
from app.errors import AppError
from app.models import Project, Region
from app.services.mask_service import net_pixel_counts

ASSUMED_DOOR_WIDTH_FEET = 3.0
PERSPECTIVE_WARNING = (
    "These measurements come from one photo. Perspective and depth make them approximate."
)


def point_distance(a: dict, b: dict) -> float:
    return math.hypot(float(b["x"]) - float(a["x"]), float(b["y"]) - float(a["y"]))


def polyline_pixel_length(points: list[dict]) -> float:
    total = 0.0
    for index in range(1, len(points)):
        total += point_distance(points[index - 1], points[index])
    return total


def door_pixel_width(points: list[dict]) -> float:
    xs = [float(point["x"]) for point in points]
    return max(xs) - min(xs)


def scale_label(method: str | None) -> str | None:
    if method == "reference":
        return "Reference-based estimate"
    if method == "door_assumption":
        return "Assumption-based estimate"
    return None


def _region_dicts(regions: list[Region]) -> list[dict]:
    return [
        {
            "id": region.id,
            "region_type": region.region_type,
            "points": region.points,
            "sort_order": region.sort_order,
        }
        for region in regions
    ]


def measure_regions(project: Project, regions: list[Region]) -> list[dict]:
    counts = {}
    if project.image_width and project.image_height and regions:
        counts = net_pixel_counts(project.image_width, project.image_height, _region_dicts(regions))

    results = []
    for region in regions:
        info = REGION_TYPES[region.region_type]
        item = {
            "region_id": region.id,
            "label": region.label,
            "region_type": region.region_type,
            "unit": None,
            "value": None,
            "source": None,
            "manual_value": region.manual_value,
            "pixel_amount": None,
        }
        if info["opening"]:
            item["source"] = "Opening, not measured"
            results.append(item)
            continue

        if info["kind"] == "polygon":
            item["unit"] = "sq ft"
            item["pixel_amount"] = counts.get(region.id)
        else:
            item["unit"] = "running ft"
            item["pixel_amount"] = round(polyline_pixel_length(region.points), 2)

        if region.manual_value is not None:
            item["value"] = round(float(region.manual_value), 2)
            item["source"] = "Manual"
        elif project.scale_feet_per_pixel:
            scale = float(project.scale_feet_per_pixel)
            if info["kind"] == "polygon":
                raw = float(item["pixel_amount"] or 0) * scale * scale
            else:
                raw = float(item["pixel_amount"] or 0) * scale
            item["value"] = round(raw, 2)
            item["source"] = scale_label(project.scale_method)
        else:
            item["source"] = "Set a scale to estimate this"
        results.append(item)
    return results


def apply_reference_scale(project: Project, points: list[dict], real_length_feet: float) -> None:
    if real_length_feet <= 0:
        raise AppError("Enter a real length greater than zero.")
    if len(points) != 2:
        raise AppError("Draw a reference line with two points.")
    pixels = point_distance(points[0], points[1])
    if pixels < 1:
        raise AppError("The reference line is too short. Click two separate points.")
    project.scale_feet_per_pixel = real_length_feet / pixels
    project.scale_method = "reference"
    project.scale_reference_feet = real_length_feet
    project.scale_reference_pixels = pixels
    project.scale_points = points
    project.scale_door_region_id = None


def apply_door_assumption(project: Project, door: Region) -> None:
    if door.region_type != "door":
        raise AppError("Choose a door region for the 3 ft assumption.")
    pixels = door_pixel_width(door.points)
    if pixels < 1:
        raise AppError("That door is too narrow in the photo to use as a scale.")
    project.scale_feet_per_pixel = ASSUMED_DOOR_WIDTH_FEET / pixels
    project.scale_method = "door_assumption"
    project.scale_reference_feet = ASSUMED_DOOR_WIDTH_FEET
    project.scale_reference_pixels = pixels
    project.scale_points = None
    project.scale_door_region_id = door.id


def clear_scale(project: Project) -> None:
    project.scale_feet_per_pixel = None
    project.scale_method = None
    project.scale_reference_feet = None
    project.scale_reference_pixels = None
    project.scale_points = None
    project.scale_door_region_id = None
