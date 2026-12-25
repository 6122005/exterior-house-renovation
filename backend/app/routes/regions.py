from fastapi import APIRouter, Depends
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.deps import get_db, require_client_id
from app.schemas.region import RegionCreate, RegionOut, RegionUpdate
from app.services import project_service, region_service

router = APIRouter(prefix="/api/projects", tags=["regions"])


def _all_regions(db, project) -> list[RegionOut]:
    regions = region_service.list_regions(db, project)
    return [RegionOut(**item) for item in region_service.region_payloads(project, regions)]


@router.get("/{project_id}/regions", response_model=list[RegionOut])
def list_regions(
    project_id: str,
    db: Session = Depends(get_db),
    client_id: str = Depends(require_client_id),
):
    project = project_service.get_owned_project(db, project_id, client_id)
    return _all_regions(db, project)


@router.post("/{project_id}/regions", response_model=list[RegionOut], status_code=201)
def create_region(
    project_id: str,
    payload: RegionCreate,
    db: Session = Depends(get_db),
    client_id: str = Depends(require_client_id),
):
    project = project_service.get_owned_project(db, project_id, client_id)
    region_service.create_region(db, project, payload)
    return _all_regions(db, project)


@router.put("/{project_id}/regions/{region_id}", response_model=list[RegionOut])
def update_region(
    project_id: str,
    region_id: str,
    payload: RegionUpdate,
    db: Session = Depends(get_db),
    client_id: str = Depends(require_client_id),
):
    project = project_service.get_owned_project(db, project_id, client_id)
    region = region_service.get_region(db, project, region_id)
    region_service.update_region(db, project, region, payload)
    return _all_regions(db, project)


@router.delete("/{project_id}/regions/{region_id}", status_code=204)
def delete_region(
    project_id: str,
    region_id: str,
    db: Session = Depends(get_db),
    client_id: str = Depends(require_client_id),
):
    project = project_service.get_owned_project(db, project_id, client_id)
    region = region_service.get_region(db, project, region_id)
    region_service.delete_region(db, project, region)
    return Response(status_code=204)
