from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.deps import get_db, require_client_id
from app.errors import AppError
from app.schemas.scale import ScaleUpdate
from app.services import project_service, region_service
from app.services.measurement_service import (
    PERSPECTIVE_WARNING,
    apply_door_assumption,
    apply_reference_scale,
    measure_regions,
    scale_label,
)
from app.services.project_service import utcnow

router = APIRouter(prefix="/api/projects", tags=["scale"])


def measurements_payload(db, project) -> dict:
    regions = region_service.list_regions(db, project)
    return {
        "scale_feet_per_pixel": project.scale_feet_per_pixel,
        "scale_method": project.scale_method,
        "scale_label": scale_label(project.scale_method),
        "scale_reference_feet": project.scale_reference_feet,
        "scale_reference_pixels": project.scale_reference_pixels,
        "scale_points": project.scale_points,
        "scale_door_region_id": project.scale_door_region_id,
        "warning": PERSPECTIVE_WARNING,
        "regions": measure_regions(project, regions),
    }


@router.get("/{project_id}/measurements")
def get_measurements(
    project_id: str,
    db: Session = Depends(get_db),
    client_id: str = Depends(require_client_id),
):
    project = project_service.get_owned_project(db, project_id, client_id)
    return measurements_payload(db, project)


@router.put("/{project_id}/scale")
def set_scale(
    project_id: str,
    payload: ScaleUpdate,
    db: Session = Depends(get_db),
    client_id: str = Depends(require_client_id),
):
    project = project_service.get_owned_project(db, project_id, client_id)
    if not project.image_width or not project.image_height:
        raise AppError("Upload a photo before setting the scale.")

    if payload.method == "reference":
        if payload.real_length_feet is None or payload.points is None:
            raise AppError("Draw a reference line and enter its real length in feet.")
        points = []
        for point in payload.points:
            if point.x < 0 or point.y < 0 or point.x > project.image_width or point.y > project.image_height:
                raise AppError("Keep the reference line inside the photo.")
            points.append({"x": round(point.x, 2), "y": round(point.y, 2)})
        apply_reference_scale(project, points, payload.real_length_feet)
    elif payload.method == "door_assumption":
        if not payload.door_region_id:
            raise AppError("Choose the door to use for the 3 ft assumption.")
        door = region_service.get_region(db, project, payload.door_region_id)
        apply_door_assumption(project, door)
    else:
        raise AppError("Use method reference or door_assumption.")

    project.updated_at = utcnow()
    db.commit()
    db.refresh(project)
    return measurements_payload(db, project)
