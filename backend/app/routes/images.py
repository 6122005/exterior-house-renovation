from fastapi import APIRouter, Depends, File, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.config import Settings
from app.deps import get_db, get_settings, require_client_id
from app.errors import AppError
from app.schemas.project import project_to_out
from app.services import project_service
from app.services.image_service import process_upload, save_processed_photo
from app.utils.files import absolute_path

router = APIRouter(prefix="/api/projects", tags=["images"])


async def read_upload(file: UploadFile, limit: int) -> bytes:
    chunks = []
    total = 0
    while True:
        chunk = await file.read(1024 * 1024)
        if not chunk:
            break
        total += len(chunk)
        if total > limit:
            raise AppError("Image must be 10 MB or smaller.")
        chunks.append(chunk)
    return b"".join(chunks)


@router.post("/{project_id}/image")
async def upload_image(
    project_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
    client_id: str = Depends(require_client_id),
):
    project = project_service.get_owned_project(db, project_id, client_id)
    data = await read_upload(file, settings.max_upload_bytes)
    photo = process_upload(data, file.filename or "", settings)
    removed = save_processed_photo(db, settings, project, photo, file.filename or "photo")
    return {
        "project": project_to_out(project),
        "resized": photo.resized,
        "regions_cleared": removed,
    }


@router.get("/{project_id}/image")
def get_image(
    project_id: str,
    kind: str = "processed",
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
    client_id: str = Depends(require_client_id),
):
    if kind not in {"processed", "original"}:
        raise AppError("Use kind=processed or kind=original.")
    project = project_service.get_owned_project(db, project_id, client_id)
    relative = project.processed_path if kind == "processed" else project.original_path
    if not relative:
        raise AppError("Upload a photo first.", status_code=404)
    path = absolute_path(settings, relative)
    if not path.exists():
        raise AppError("The photo file is missing. Please upload it again.", status_code=404)
    media_type = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
    return FileResponse(path, media_type=media_type, headers={"Cache-Control": "no-store"})
