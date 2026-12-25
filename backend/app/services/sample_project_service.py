"""Rebuild the shared demo project on startup (see documentation/LIMITATIONS.md)."""

from pathlib import Path
from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.config import Settings
from app.models import Design, Project, Region
from app.schemas.design import AssignmentIn
from app.services import design_service, region_service
from app.services.estimation_service import build_estimate
from app.services.image_service import process_upload, save_processed_photo
from app.services.material_service import list_materials
from app.services.measurement_service import apply_reference_scale
from app.services.preview_service import render_preview
from app.services.project_service import utcnow
from app.utils.files import absolute_path, project_folder, remove_project_files

# Fixed ids so the frontend can link to the demo without a search call.
SAMPLE_CLIENT_ID = "00000000-0000-4000-8000-000000000001"
SAMPLE_PROJECT_ID = "11111111-1111-4111-8111-111111111111"
SAMPLE_DESIGN_ID = "22222222-2222-4222-8222-222222222222"
SAMPLE_WALL_ID = "33333333-3333-4333-8333-333333333333"
SAMPLE_DOOR_ID = "44444444-4444-4444-8444-444444444444"
SAMPLE_WINDOW_LEFT_ID = "55555555-5555-4555-8555-555555555555"
SAMPLE_WINDOW_RIGHT_ID = "66666666-6666-4666-8666-666666666666"


def sample_photo_path(settings: Settings) -> Path:
    return settings.root_dir / "sample_data" / "facade.jpg"


def recreate_sample_project(db: Session, settings: Settings) -> None:
    photo = sample_photo_path(settings)
    if not photo.is_file():
        return

    existing = db.get(Project, SAMPLE_PROJECT_ID)
    if existing:
        remove_project_files(settings, SAMPLE_PROJECT_ID)
        db.execute(delete(Project).where(Project.id == SAMPLE_PROJECT_ID))
        db.commit()

    now = utcnow()
    project = Project(
        id=SAMPLE_PROJECT_ID,
        client_id=SAMPLE_CLIENT_ID,
        name="Sample facade (demo)",
        created_at=now,
        updated_at=now,
        image_revision=0,
    )
    db.add(project)
    db.commit()

    data = photo.read_bytes()
    processed = process_upload(data, photo.name, settings)
    save_processed_photo(db, settings, project, processed, photo.name)
    db.refresh(project)

    regions_spec = [
        (SAMPLE_WALL_ID, "main_wall", "Front wall", 1, _wall_points()),
        (SAMPLE_WINDOW_LEFT_ID, "window", "Left window", 2, _window_left_points()),
        (SAMPLE_WINDOW_RIGHT_ID, "window", "Right window", 3, _window_right_points()),
        (SAMPLE_DOOR_ID, "door", "Front door", 4, _door_points()),
    ]
    for region_id, region_type, label, sort_order, points in regions_spec:
        region = Region(
            id=region_id,
            project_id=project.id,
            region_type=region_type,
            label=label,
            points=points,
            confirmed=True,
            sort_order=sort_order,
            manual_value=None,
            created_at=now,
            updated_at=now,
        )
        db.add(region)
    db.commit()

    apply_reference_scale(
        project,
        [{"x": 220, "y": 280}, {"x": 1060, "y": 280}],
        40.0,
    )
    project.updated_at = utcnow()
    db.commit()

    design = Design(
        id=SAMPLE_DESIGN_ID,
        project_id=project.id,
        name="Terracotta paint",
        preview_revision=0,
        created_at=now,
        updated_at=now,
    )
    db.add(design)
    project.active_design_id = design.id
    db.commit()

    paint = next(item for item in list_materials(db) if item.category == "paint")
    wall_region = db.get(Region, SAMPLE_WALL_ID)
    design_service.save_assignments(
        db,
        project,
        design,
        [AssignmentIn(region_id=wall_region.id, material_id=paint.id)],
    )
    design = design_service.get_design(db, project, SAMPLE_DESIGN_ID)

    regions = region_service.list_regions(db, project)
    region_dicts = [
        {
            "id": region.id,
            "region_type": region.region_type,
            "points": region.points,
            "sort_order": region.sort_order,
        }
        for region in regions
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
        region_dicts,
        assignments,
        str(absolute_path(settings, relative)),
    )
    design.preview_path = relative
    design.preview_revision = 1

    payload = build_estimate(project, design, regions)
    design.estimate_data = payload
    design.estimate_revision = 1
    project.updated_at = utcnow()
    db.commit()


def _wall_points():
    return [
        {"x": 220, "y": 280},
        {"x": 1060, "y": 280},
        {"x": 1060, "y": 700},
        {"x": 220, "y": 700},
    ]


def _door_points():
    return [
        {"x": 560, "y": 430},
        {"x": 720, "y": 430},
        {"x": 720, "y": 700},
        {"x": 560, "y": 700},
    ]


def _window_left_points():
    return [
        {"x": 300, "y": 360},
        {"x": 460, "y": 360},
        {"x": 460, "y": 500},
        {"x": 300, "y": 500},
    ]


def _window_right_points():
    return [
        {"x": 820, "y": 360},
        {"x": 980, "y": 360},
        {"x": 980, "y": 500},
        {"x": 820, "y": 500},
    ]