import math
from uuid import uuid4

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.constants import MAX_LABEL_LENGTH, MAX_POINTS, MAX_REGIONS_PER_PROJECT, REGION_TYPES
from app.errors import AppError
from app.models import Project, Region
from app.services.mask_service import net_pixel_counts
from app.services.measurement_service import clear_scale, measure_regions
from app.services.project_service import utcnow


def _kind(region_type: str) -> str:
    info = REGION_TYPES.get(region_type)
    if info is None:
        names = ", ".join(item["label"] for item in REGION_TYPES.values())
        raise AppError(f"Unknown region type. Choose one of: {names}.")
    return info["kind"]


def _clean_points(points, width: int, height: int, kind: str) -> list[dict]:
    if len(points) > MAX_POINTS:
        raise AppError(f"A region can have at most {MAX_POINTS} points.")
    if kind == "polygon" and len(points) < 3:
        raise AppError("Add at least 3 points around an area.")
    if kind == "polyline" and len(points) < 2:
        raise AppError("Add at least 2 points for a line.")

    cleaned = []
    for point in points:
        x = float(point.x)
        y = float(point.y)
        if not math.isfinite(x) or not math.isfinite(y):
            raise AppError("Points must be normal numbers.")
        x = round(x, 2)
        y = round(y, 2)
        if x < 0 or y < 0 or x > width or y > height:
            raise AppError("Keep every point inside the photo.")
        cleaned.append({"x": x, "y": y})

    xs = [point["x"] for point in cleaned]
    ys = [point["y"] for point in cleaned]
    if max(xs) - min(xs) < 1 and max(ys) - min(ys) < 1:
        raise AppError("Spread the points out. This shape is too small to use.")
    return cleaned


def _next_label(db: Session, project_id: str, region_type: str) -> str:
    base = REGION_TYPES[region_type]["label"]
    existing = db.scalar(
        select(func.count())
        .select_from(Region)
        .where(Region.project_id == project_id, Region.region_type == region_type)
    )
    return f"{base} {int(existing or 0) + 1}"


def _require_image(project: Project) -> None:
    if not project.image_width or not project.image_height:
        raise AppError("Upload a photo before marking regions.")


def list_regions(db: Session, project: Project) -> list[Region]:
    return list(
        db.scalars(
            select(Region)
            .where(Region.project_id == project.id)
            .order_by(Region.sort_order.asc(), Region.created_at.asc())
        ).all()
    )


def region_payloads(project: Project, regions: list[Region]) -> list[dict]:
    counts = {}
    if project.image_width and project.image_height and regions:
        counts = net_pixel_counts(
            project.image_width,
            project.image_height,
            [
                {
                    "id": region.id,
                    "region_type": region.region_type,
                    "points": region.points,
                    "sort_order": region.sort_order,
                }
                for region in regions
            ],
        )
    measurements = {item["region_id"]: item for item in measure_regions(project, regions)}
    payloads = []
    for region in regions:
        info = REGION_TYPES[region.region_type]
        measured = measurements.get(region.id, {})
        payloads.append(
            {
                "id": region.id,
                "project_id": region.project_id,
                "region_type": region.region_type,
                "label": region.label,
                "kind": info["kind"],
                "opening": info["opening"],
                "points": region.points,
                "confirmed": region.confirmed,
                "sort_order": region.sort_order,
                "net_pixels": counts.get(region.id),
                "manual_value": region.manual_value,
                "measured_value": measured.get("value"),
                "measure_unit": measured.get("unit"),
                "measure_source": measured.get("source"),
            }
        )
    return payloads


def create_region(db: Session, project: Project, data) -> Region:
    _require_image(project)
    count = db.scalar(
        select(func.count()).select_from(Region).where(Region.project_id == project.id)
    )
    if int(count or 0) >= MAX_REGIONS_PER_PROJECT:
        raise AppError(f"This project already has {MAX_REGIONS_PER_PROJECT} regions.")

    kind = _kind(data.region_type)
    points = _clean_points(data.points, project.image_width, project.image_height, kind)
    label = (data.label or "").strip()
    if not label:
        label = _next_label(db, project.id, data.region_type)
    if len(label) > MAX_LABEL_LENGTH:
        raise AppError("Use a shorter name (60 characters or less).")

    current = db.scalar(
        select(func.max(Region.sort_order)).where(Region.project_id == project.id)
    )
    now = utcnow()
    region = Region(
        id=str(uuid4()),
        project_id=project.id,
        region_type=data.region_type,
        label=label,
        points=points,
        confirmed=bool(data.confirmed),
        sort_order=int(current or 0) + 1,
        created_at=now,
        updated_at=now,
    )
    project.updated_at = now
    db.add(region)
    db.commit()
    db.refresh(region)
    return region


def get_region(db: Session, project: Project, region_id: str) -> Region:
    region = db.get(Region, region_id)
    if region is None or region.project_id != project.id:
        raise AppError("Region not found.", status_code=404)
    return region


def update_region(db: Session, project: Project, region: Region, data) -> Region:
    _require_image(project)
    region_type = data.region_type or region.region_type
    new_kind = _kind(region_type)
    old_kind = _kind(region.region_type)
    if data.region_type and new_kind != old_kind:
        raise AppError(
            "Areas and lines are different shapes. Delete this mark and draw the new one."
        )

    if data.points is not None:
        region.points = _clean_points(data.points, project.image_width, project.image_height, new_kind)
        region.confirmed = False
        region.manual_value = None
        if project.scale_door_region_id == region.id:
            clear_scale(project)
    if data.region_type:
        region.region_type = region_type
        if data.points is None:
            region.confirmed = False
    if data.label is not None:
        label = data.label.strip()
        if not label:
            raise AppError("Enter a name for this region.")
        if len(label) > MAX_LABEL_LENGTH:
            raise AppError("Use a shorter name (60 characters or less).")
        region.label = label
    if data.confirmed is not None and data.points is None and data.region_type is None:
        region.confirmed = data.confirmed
    if data.clear_manual:
        region.manual_value = None
    elif data.manual_value is not None:
        if data.manual_value <= 0:
            raise AppError("A manual measurement must be greater than zero.")
        region.manual_value = data.manual_value

    now = utcnow()
    region.updated_at = now
    project.updated_at = now
    db.commit()
    db.refresh(region)
    return region


def delete_region(db: Session, project: Project, region: Region) -> None:
    now = utcnow()
    if project.scale_door_region_id == region.id:
        clear_scale(project)
    project.updated_at = now
    db.delete(region)
    db.commit()
