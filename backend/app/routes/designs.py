from fastapi import APIRouter, Depends, Request
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.deps import get_db, require_client_id
from app.errors import AppError
from app.schemas.design import AssignmentList, DesignCreate
from app.services import design_service, project_service, region_service
from app.services.preview_service import render_preview
from app.services.project_service import utcnow
from app.utils.files import absolute_path, project_folder

router = APIRouter(prefix="/api/projects", tags=["designs"])


@router.get("/{project_id}/designs")
def list_designs(
    project_id: str,
    db: Session = Depends(get_db),
    client_id: str = Depends(require_client_id),
):
    project = project_service.get_owned_project(db, project_id, client_id)
    return [design_service.design_to_dict(design) for design in design_service.list_designs(db, project)]


@router.post("/{project_id}/designs", status_code=201)
def create_design(
    project_id: str,
    payload: DesignCreate,
    db: Session = Depends(get_db),
    client_id: str = Depends(require_client_id),
):
    project = project_service.get_owned_project(db, project_id, client_id)
    design = design_service.create_design(db, project, payload.name, payload.copy_from_id)
    return design_service.design_to_dict(design)


@router.put("/{project_id}/designs/{design_id}/activate")
def activate_design(
    project_id: str,
    design_id: str,
    db: Session = Depends(get_db),
    client_id: str = Depends(require_client_id),
):
    project = project_service.get_owned_project(db, project_id, client_id)
    design = design_service.get_design(db, project, design_id)
    project.active_design_id = design.id
    project.updated_at = utcnow()
    db.commit()
    return design_service.design_to_dict(design)


@router.put("/{project_id}/designs/{design_id}/assignments")
def save_assignments(
    project_id: str,
    design_id: str,
    payload: AssignmentList,
    db: Session = Depends(get_db),
    client_id: str = Depends(require_client_id),
):
    project = project_service.get_owned_project(db, project_id, client_id)
    design = design_service.get_design(db, project, design_id)
    updated = design_service.save_assignments(db, project, design, payload.assignments)
    return design_service.design_to_dict(updated)


@router.post("/{project_id}/designs/{design_id}/redesign")
def redesign(
    project_id: str,
    design_id: str,
    request: Request,
    db: Session = Depends(get_db),
    client_id: str = Depends(require_client_id),
):
    project = project_service.get_owned_project(db, project_id, client_id)
    design = design_service.get_design(db, project, design_id)
    if not project.processed_path or not project.image_width or not project.image_height:
        raise AppError("Upload a photo before creating a preview.")
    if not design.assignments:
        raise AppError("Assign at least one material before creating a preview.")

    settings = request.app.state.settings
    regions = [
        {
            "id": region.id,
            "region_type": region.region_type,
            "points": region.points,
            "sort_order": region.sort_order,
        }
        for region in region_service.list_regions(db, project)
    ]
    assignments = {
        assignment.region_id: {
            "preview_kind": assignment.preview_kind,
            "color_hex": assignment.color_hex,
            "texture_key": assignment.texture_key,
        }
        for assignment in design.assignments
    }
    folder = project_folder(settings, project.id) / "designs"
    folder.mkdir(parents=True, exist_ok=True)
    relative = f"uploads/{project.id}/designs/{design.id}.png"
    render_preview(
        settings,
        str(absolute_path(settings, project.processed_path)),
        project.image_width,
        project.image_height,
        regions,
        assignments,
        str(absolute_path(settings, relative)),
    )
    design.preview_path = relative
    design.preview_revision = (design.preview_revision or 0) + 1
    design.updated_at = utcnow()
    project.active_design_id = design.id
    db.commit()
    db.refresh(design)
    return design_service.design_to_dict(design)


@router.get("/{project_id}/designs/{design_id}/preview")
def get_preview(
    project_id: str,
    design_id: str,
    request: Request,
    db: Session = Depends(get_db),
    client_id: str = Depends(require_client_id),
):
    project = project_service.get_owned_project(db, project_id, client_id)
    design = design_service.get_design(db, project, design_id)
    if not design.preview_path:
        raise AppError("Create a preview first.", status_code=404)
    path = absolute_path(request.app.state.settings, design.preview_path)
    if not path.exists():
        raise AppError("The preview file is missing. Create the preview again.", status_code=404)
    return FileResponse(path, media_type="image/png", headers={"Cache-Control": "no-store"})
