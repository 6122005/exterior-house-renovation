from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.constants import MAX_PROJECT_NAME_LENGTH
from app.errors import AppError
from app.models import Project


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def get_owned_project(db: Session, project_id: str, client_id: str) -> Project:
    project = db.get(Project, project_id)
    # Same message if it is missing or belongs to someone else.
    if project is None or project.client_id != client_id:
        raise AppError("Project not found.", status_code=404)
    return project


def create_project(db: Session, client_id: str, name: str) -> Project:
    clean = name.strip()
    if not clean:
        raise AppError("Enter a project name.")
    if len(clean) > MAX_PROJECT_NAME_LENGTH:
        raise AppError("Use a name under 80 characters.")
    now = utcnow()
    project = Project(
        id=str(uuid4()),
        client_id=client_id,
        name=clean,
        created_at=now,
        updated_at=now,
        image_revision=0,
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


def list_projects(db: Session, client_id: str) -> list[Project]:
    return list(
        db.scalars(
            select(Project)
            .where(Project.client_id == client_id)
            .order_by(Project.updated_at.desc())
        ).all()
    )


def rename_project(db: Session, project: Project, name: str) -> Project:
    clean = name.strip()
    if not clean:
        raise AppError("Enter a project name.")
    if len(clean) > MAX_PROJECT_NAME_LENGTH:
        raise AppError("Use a name under 80 characters.")
    project.name = clean
    project.updated_at = utcnow()
    db.commit()
    db.refresh(project)
    return project


def delete_project(db: Session, settings, project: Project) -> None:
    from app.utils.files import remove_project_files

    remove_project_files(settings, project.id)
    db.delete(project)
    db.commit()
