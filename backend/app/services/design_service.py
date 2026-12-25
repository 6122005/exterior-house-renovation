from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.errors import AppError
from app.models import Assignment, Design, Material, Project, Region
from app.services.estimation_service import validate_rates
from app.services.material_service import get_material
from app.services.project_service import utcnow
from app.services.region_service import list_regions


def list_designs(db: Session, project: Project) -> list[Design]:
    return list(
        db.scalars(
            select(Design)
            .where(Design.project_id == project.id)
            .order_by(Design.created_at.asc())
        ).all()
    )


def get_design(db: Session, project: Project, design_id: str) -> Design:
    design = db.get(Design, design_id)
    if design is None or design.project_id != project.id:
        raise AppError("Design not found.", status_code=404)
    return design


def _clean_name(name: str) -> str:
    clean = (name or "").strip()
    if not clean:
        raise AppError("Enter a design name.")
    if len(clean) > 80:
        raise AppError("Use a design name under 80 characters.")
    return clean


def create_design(db: Session, project: Project, name: str, copy_from_id: str | None = None) -> Design:
    now = utcnow()
    design = Design(
        id=str(uuid4()),
        project_id=project.id,
        name=_clean_name(name),
        preview_revision=0,
        created_at=now,
        updated_at=now,
    )
    db.add(design)
    db.flush()

    if copy_from_id:
        source = get_design(db, project, copy_from_id)
        for assignment in source.assignments:
            db.add(_copy_assignment(design.id, assignment))

    project.active_design_id = design.id
    project.updated_at = now
    db.commit()
    db.refresh(design)
    return design


def _copy_assignment(design_id: str, assignment: Assignment) -> Assignment:
    return Assignment(
        id=str(uuid4()),
        design_id=design_id,
        region_id=assignment.region_id,
        material_id=assignment.material_id,
        material_name=assignment.material_name,
        category=assignment.category,
        unit=assignment.unit,
        material_rate=assignment.material_rate,
        labour_rate=assignment.labour_rate,
        coverage=assignment.coverage,
        wastage=assignment.wastage,
        coats=assignment.coats,
        tile_area=assignment.tile_area,
        preview_kind=assignment.preview_kind,
        color_hex=assignment.color_hex,
        texture_key=assignment.texture_key,
    )


def _snapshot(design_id: str, region: Region, material: Material) -> Assignment:
    if region.region_type not in material.allowed_region_types:
        raise AppError(f"{material.name} cannot be used on {region.label}.")
    return Assignment(
        id=str(uuid4()),
        design_id=design_id,
        region_id=region.id,
        material_id=material.id,
        material_name=material.name,
        category=material.category,
        unit=material.unit,
        material_rate=material.material_rate,
        labour_rate=material.labour_rate,
        coverage=material.coverage,
        wastage=material.wastage,
        coats=material.coats,
        tile_area=material.tile_area,
        preview_kind=material.preview_kind,
        color_hex=material.color_hex,
        texture_key=material.texture_key,
    )


def save_assignments(db: Session, project: Project, design: Design, items: list) -> Design:
    regions = {region.id: region for region in list_regions(db, project)}
    for assignment in list(design.assignments):
        db.delete(assignment)
    db.flush()

    seen = set()
    for item in items:
        if item.region_id in seen:
            raise AppError("Each region can have only one material in a design.")
        seen.add(item.region_id)
        region = regions.get(item.region_id)
        if region is None:
            raise AppError("One of the regions is not in this project.")
        if not item.material_id:
            continue
        material = get_material(db, item.material_id)
        db.add(_snapshot(design.id, region, material))

    now = utcnow()
    design.updated_at = now
    design.preview_path = None
    design.estimate_data = None
    project.active_design_id = design.id
    project.updated_at = now
    db.commit()
    db.refresh(design)
    return design


def update_assignment_rates(db: Session, design: Design, updates: list) -> Design:
    by_region = {assignment.region_id: assignment for assignment in design.assignments}
    for item in updates:
        assignment = by_region.get(item.region_id)
        if assignment is None:
            raise AppError("One of the regions is not assigned in this design.")
        validate_rates(
            material_rate=item.material_rate,
            labour_rate=item.labour_rate,
            coverage=item.coverage,
            wastage=item.wastage,
            coats=item.coats,
        )
        if item.material_rate is not None:
            assignment.material_rate = item.material_rate
        if item.labour_rate is not None:
            assignment.labour_rate = item.labour_rate
        if item.coverage is not None:
            assignment.coverage = item.coverage
        if item.wastage is not None:
            assignment.wastage = item.wastage
        if item.coats is not None:
            assignment.coats = item.coats
    design.updated_at = utcnow()
    db.commit()
    db.refresh(design)
    return design


def design_to_dict(design: Design) -> dict:
    return {
        "id": design.id,
        "project_id": design.project_id,
        "name": design.name,
        "preview_revision": design.preview_revision or 0,
        "has_preview": bool(design.preview_path),
        "has_estimate": design.estimate_data is not None,
        "estimate_revision": design.estimate_revision or 0,
        "assignments": [
            {
                "region_id": assignment.region_id,
                "material_id": assignment.material_id,
                "material_name": assignment.material_name,
                "category": assignment.category,
                "unit": assignment.unit,
                "material_rate": assignment.material_rate,
                "labour_rate": assignment.labour_rate,
                "coverage": assignment.coverage,
                "wastage": assignment.wastage,
                "coats": assignment.coats,
                "tile_area": assignment.tile_area,
                "color_hex": assignment.color_hex,
                "texture_key": assignment.texture_key,
            }
            for assignment in design.assignments
        ],
    }
