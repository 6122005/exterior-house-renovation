from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import Settings
from app.errors import AppError
from app.models import Material
from app.services.texture_service import ensure_textures

WALL_TYPES = ["main_wall", "balcony", "pillar", "parapet", "gate"]
PAINT_TYPES = WALL_TYPES + ["roof_edge"]

SEED_MATERIALS = [
    {
        "name": "Exterior paint, warm white",
        "category": "paint",
        "color_hex": "#F4F0E6",
        "description": "Demo exterior paint. Two coats. Rate is for practice, not a shop quote.",
    },
    {
        "name": "Exterior paint, cream",
        "category": "paint",
        "color_hex": "#E7D7B8",
        "description": "Demo cream exterior paint.",
    },
    {
        "name": "Exterior paint, terracotta",
        "category": "paint",
        "color_hex": "#C4654A",
        "description": "Demo terracotta exterior paint.",
    },
    {
        "name": "Exterior paint, sage",
        "category": "paint",
        "color_hex": "#8A9A7B",
        "description": "Demo sage exterior paint.",
    },
    {
        "name": "Exterior paint, stone grey",
        "category": "paint",
        "color_hex": "#9A958C",
        "description": "Demo grey exterior paint.",
    },
    {
        "name": "Exterior paint, deep blue",
        "category": "paint",
        "color_hex": "#3E5C76",
        "description": "Demo blue exterior paint.",
    },
]


def seed_materials(db: Session, settings: Settings) -> None:
    ensure_textures(settings)
    existing = db.scalar(select(Material.id).limit(1))
    if existing:
        return

    rows = []
    for item in SEED_MATERIALS:
        rows.append(
            Material(
                id=str(uuid4()),
                name=item["name"],
                category="paint",
                unit="litre",
                material_rate=350,
                labour_rate=20,
                coverage=100,
                wastage=0.10,
                coats=2,
                tile_area=None,
                description=item["description"],
                preview_kind="color",
                color_hex=item["color_hex"],
                texture_key=None,
                allowed_region_types=PAINT_TYPES,
            )
        )

    extras = [
        ("Stone cladding", "cladding", "sq ft", 180, 50, 1, 0.10, 1, None, "texture", "#967E66", "stone", WALL_TYPES, "Demo stone cladding."),
        ("Wall tiles 2x2 ft", "tiles", "tile", 120, 40, 4, 0.10, 1, 4, "texture", "#D6CEC4", "tiles", WALL_TYPES, "Demo wall tiles. The material rate is per sq ft."),
        ("Texture finish", "texture", "sq ft", 90, 20, 1, 0.10, 1, None, "texture", "#B7A898", "stucco", WALL_TYPES, "Demo textured finish."),
        ("Decorative panels", "panels", "sq ft", 250, 60, 1, 0.10, 1, None, "texture", "#B07A4E", "panels", WALL_TYPES, "Demo decorative panels."),
        ("Glass railing", "railing", "running ft", 1200, 200, 1, 0.0, 1, None, "color", "#8FBFCF", None, ["railing"], "Demo glass railing, priced per running foot."),
        ("Metal railing", "railing", "running ft", 700, 150, 1, 0.0, 1, None, "color", "#4B5563", None, ["railing"], "Demo metal railing, priced per running foot."),
    ]
    for name, category, unit, material_rate, labour_rate, coverage, wastage, coats, tile_area, preview_kind, color_hex, texture_key, allowed, description in extras:
        rows.append(
            Material(
                id=str(uuid4()),
                name=name,
                category=category,
                unit=unit,
                material_rate=material_rate,
                labour_rate=labour_rate,
                coverage=coverage,
                wastage=wastage,
                coats=coats,
                tile_area=tile_area,
                description=description,
                preview_kind=preview_kind,
                color_hex=color_hex,
                texture_key=texture_key,
                allowed_region_types=allowed,
            )
        )
    db.add_all(rows)
    db.commit()


def list_materials(db: Session, category: str | None = None) -> list[Material]:
    query = select(Material).order_by(Material.category.asc(), Material.name.asc())
    if category:
        query = query.where(Material.category == category)
    return list(db.scalars(query).all())


def get_material(db: Session, material_id: str) -> Material:
    material = db.get(Material, material_id)
    if material is None:
        raise AppError("Material not found.", status_code=404)
    return material


def material_to_dict(material: Material) -> dict:
    return {
        "id": material.id,
        "name": material.name,
        "category": material.category,
        "unit": material.unit,
        "material_rate": material.material_rate,
        "labour_rate": material.labour_rate,
        "coverage": material.coverage,
        "wastage": material.wastage,
        "coats": material.coats,
        "tile_area": material.tile_area,
        "description": material.description,
        "preview_kind": material.preview_kind,
        "color_hex": material.color_hex,
        "texture_key": material.texture_key,
        "allowed_region_types": material.allowed_region_types,
        "rate_note": "Demo rate in INR, not a market quotation.",
    }


def update_material(db: Session, material: Material, data) -> Material:
    if data.material_rate is not None:
        if data.material_rate < 0:
            raise AppError("Material rate cannot be negative.")
        material.material_rate = data.material_rate
    if data.labour_rate is not None:
        if data.labour_rate < 0:
            raise AppError("Labour rate cannot be negative.")
        material.labour_rate = data.labour_rate
    if data.coverage is not None:
        if data.coverage <= 0:
            raise AppError("Coverage must be greater than zero.")
        material.coverage = data.coverage
    if data.wastage is not None:
        if data.wastage < 0:
            raise AppError("Wastage cannot be negative.")
        material.wastage = data.wastage
    if data.coats is not None:
        if data.coats <= 0:
            raise AppError("Coats must be greater than zero.")
        material.coats = data.coats
    if data.description is not None:
        material.description = data.description.strip()
    db.commit()
    db.refresh(material)
    return material
