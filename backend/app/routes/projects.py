from fastapi import APIRouter, Depends, Request
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.deps import get_db, require_client_id
from app.schemas.project import ProjectCreate, ProjectOut, ProjectUpdate, project_to_out
from app.services import project_service

router = APIRouter(prefix="/api/projects", tags=["projects"])


@router.get("", response_model=list[ProjectOut])
def list_projects(db: Session = Depends(get_db), client_id: str = Depends(require_client_id)):
    projects = project_service.list_projects(db, client_id)
    return [project_to_out(project) for project in projects]


@router.post("", response_model=ProjectOut, status_code=201)
def create_project(
    payload: ProjectCreate,
    db: Session = Depends(get_db),
    client_id: str = Depends(require_client_id),
):
    project = project_service.create_project(db, client_id, payload.name)
    return project_to_out(project)


@router.get("/{project_id}", response_model=ProjectOut)
def get_project(
    project_id: str,
    db: Session = Depends(get_db),
    client_id: str = Depends(require_client_id),
):
    project = project_service.get_owned_project(db, project_id, client_id)
    return project_to_out(project)


@router.put("/{project_id}", response_model=ProjectOut)
def rename_project(
    project_id: str,
    payload: ProjectUpdate,
    db: Session = Depends(get_db),
    client_id: str = Depends(require_client_id),
):
    project = project_service.get_owned_project(db, project_id, client_id)
    updated = project_service.rename_project(db, project, payload.name)
    return project_to_out(updated)


@router.delete("/{project_id}", status_code=204)
def delete_project(
    project_id: str,
    request: Request,
    db: Session = Depends(get_db),
    client_id: str = Depends(require_client_id),
):
    project = project_service.get_owned_project(db, project_id, client_id)
    project_service.delete_project(db, request.app.state.settings, project)
    return Response(status_code=204)
