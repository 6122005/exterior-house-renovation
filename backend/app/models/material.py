from sqlalchemy import Float, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Material(Base):
    __tablename__ = "materials"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    name: Mapped[str] = mapped_column(String(80))
    category: Mapped[str] = mapped_column(String(32), index=True)
    unit: Mapped[str] = mapped_column(String(32))
    material_rate: Mapped[float] = mapped_column(Float)
    labour_rate: Mapped[float] = mapped_column(Float)
    coverage: Mapped[float] = mapped_column(Float)
    wastage: Mapped[float] = mapped_column(Float)
    coats: Mapped[int] = mapped_column(Integer, default=1)
    tile_area: Mapped[float | None] = mapped_column(Float, nullable=True)
    description: Mapped[str] = mapped_column(Text)
    preview_kind: Mapped[str] = mapped_column(String(16))
    color_hex: Mapped[str] = mapped_column(String(7))
    texture_key: Mapped[str | None] = mapped_column(String(32), nullable=True)
    allowed_region_types: Mapped[list] = mapped_column(JSON)
