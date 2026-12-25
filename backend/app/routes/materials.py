import io

from fastapi import APIRouter, Depends
from fastapi.responses import Response
from PIL import Image
from sqlalchemy.orm import Session

from app.config import Settings
from app.deps import get_db, get_settings
from app.schemas.material import MaterialUpdate
from app.services import material_service
from app.services.texture_service import load_texture

router = APIRouter(prefix="/api/materials", tags=["materials"])


@router.get("")
def list_materials(category: str | None = None, db: Session = Depends(get_db)):
    return [material_service.material_to_dict(item) for item in material_service.list_materials(db, category)]


@router.put("/{material_id}")
def update_material(material_id: str, payload: MaterialUpdate, db: Session = Depends(get_db)):
    material = material_service.get_material(db, material_id)
    updated = material_service.update_material(db, material, payload)
    return material_service.material_to_dict(updated)


@router.get("/{material_id}/swatch")
def material_swatch(
    material_id: str,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
):
    material = material_service.get_material(db, material_id)
    if material.preview_kind == "texture" and material.texture_key:
        pixels = load_texture(settings, material.texture_key)
        image = Image.fromarray(pixels, "RGB")
    else:
        color = material.color_hex.lstrip("#")
        rgb = tuple(int(color[index : index + 2], 16) for index in (0, 2, 4))
        image = Image.new("RGB", (96, 96), rgb)
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return Response(content=buffer.getvalue(), media_type="image/png")
