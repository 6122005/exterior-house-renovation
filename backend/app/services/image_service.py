import io
import shutil
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.config import Settings
from app.errors import AppError
from app.models import Design, Project, Region
from app.services.measurement_service import clear_scale
from app.services.project_service import utcnow
from app.utils.files import project_folder


@dataclass
class ProcessedPhoto:
    original_bytes: bytes
    original_ext: str
    processed: Image.Image
    width: int
    height: int
    resized: bool


def _mean_brightness(image: Image.Image) -> float:
    grey = np.asarray(image.convert("L"))
    return float(grey.mean())


def _laplacian_variance(image: Image.Image) -> float:
    grey = np.asarray(image.convert("L"))
    return float(cv2.Laplacian(grey, cv2.CV_64F).var())


def _to_rgb(image: Image.Image) -> Image.Image:
    if image.mode == "RGB":
        return image
    if image.mode == "RGBA":
        background = Image.new("RGB", image.size, (255, 255, 255))
        background.paste(image, mask=image.getchannel("A"))
        return background
    return image.convert("RGB")


def _resize_longest_side(image: Image.Image, max_side: int) -> tuple[Image.Image, bool]:
    width, height = image.size
    longest = max(width, height)
    if longest <= max_side:
        return image, False
    scale = max_side / longest
    new_size = (max(1, round(width * scale)), max(1, round(height * scale)))
    return image.resize(new_size, Image.Resampling.LANCZOS), True


def process_upload(data: bytes, filename: str, settings: Settings) -> ProcessedPhoto:
    if not data:
        raise AppError("This file is empty. Choose a JPG or PNG photo.")
    if len(data) > settings.max_upload_bytes:
        raise AppError("Image must be 10 MB or smaller.")

    extension = Path(filename or "").suffix.lower()
    if extension not in {".jpg", ".jpeg", ".png"}:
        raise AppError("Please upload a JPG or PNG image.")

    Image.MAX_IMAGE_PIXELS = settings.max_pixels
    try:
        with Image.open(io.BytesIO(data)) as opened:
            opened.load()
            image = opened.copy()
            image_format = opened.format
    except Image.DecompressionBombError as exc:
        raise AppError("This photo is too large to process. Please use a smaller image.") from exc
    except (UnidentifiedImageError, OSError) as exc:
        raise AppError("This file is not a valid JPG or PNG image.") from exc

    if extension in {".jpg", ".jpeg"} and image_format != "JPEG":
        raise AppError("This file is not a valid JPG or PNG image.")
    if extension == ".png" and image_format != "PNG":
        raise AppError("This file is not a valid JPG or PNG image.")

    # The uploaded file is stored unchanged. The working copy is rotated upright.
    oriented = ImageOps.exif_transpose(image) or image
    rgb = _to_rgb(oriented)
    width, height = rgb.size
    if width < settings.min_width or height < settings.min_height:
        raise AppError(
            f"This photo is {width} × {height}, which is too small. "
            f"Use at least {settings.min_width} × {settings.min_height} pixels."
        )

    processed, resized = _resize_longest_side(rgb, settings.max_long_side)
    brightness = _mean_brightness(processed)
    if brightness < settings.min_brightness:
        raise AppError("This photo is too dark. Take it in better light.")
    if brightness > settings.max_brightness:
        raise AppError("This photo is too bright. Avoid glare and overexposure.")
    if _laplacian_variance(processed) < settings.min_laplacian_variance:
        raise AppError("This photo is too blurry. Hold the camera steady and try again.")

    return ProcessedPhoto(
        original_bytes=data,
        original_ext=".jpg" if extension == ".jpeg" else extension,
        processed=processed,
        width=processed.size[0],
        height=processed.size[1],
        resized=resized,
    )


def save_processed_photo(
    db: Session,
    settings: Settings,
    project: Project,
    photo: ProcessedPhoto,
    original_filename: str,
) -> int:
    """Write the new photo, then drop regions. Returns how many regions were removed."""
    folder = project_folder(settings, project.id)
    staging = folder.parent / f"{project.id}_new"
    if staging.exists():
        shutil.rmtree(staging)
    staging.mkdir(parents=True)

    original_name = f"original{photo.original_ext}"
    (staging / original_name).write_bytes(photo.original_bytes)
    photo.processed.save(staging / "processed.png", format="PNG")

    if folder.exists():
        shutil.rmtree(folder)
    staging.rename(folder)

    removed = db.scalar(
        select(func.count()).select_from(Region).where(Region.project_id == project.id)
    )
    removed = int(removed or 0)
    if removed:
        db.execute(delete(Region).where(Region.project_id == project.id))
    db.execute(delete(Design).where(Design.project_id == project.id))
    clear_scale(project)
    project.active_design_id = None

    safe_name = Path(original_filename).name or original_name
    project.original_filename = safe_name[:120]
    project.original_path = f"uploads/{project.id}/{original_name}"
    project.processed_path = f"uploads/{project.id}/processed.png"
    project.image_width = photo.width
    project.image_height = photo.height
    project.image_revision = (project.image_revision or 0) + 1
    project.updated_at = utcnow()
    db.commit()
    db.refresh(project)
    return removed
