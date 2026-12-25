from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Design(Base):
    __tablename__ = "designs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    project_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="CASCADE"), index=True
    )
    name: Mapped[str] = mapped_column(String(80))
    preview_path: Mapped[str | None] = mapped_column(String(255), nullable=True)
    preview_revision: Mapped[int] = mapped_column(Integer, default=0)
    estimate_data: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    estimate_revision: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    project: Mapped["Project"] = relationship(back_populates="designs")
    assignments: Mapped[list["Assignment"]] = relationship(
        back_populates="design",
        cascade="all, delete-orphan",
    )


class Assignment(Base):
    __tablename__ = "assignments"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    design_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("designs.id", ondelete="CASCADE"), index=True
    )
    region_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("regions.id", ondelete="CASCADE"), index=True
    )
    material_id: Mapped[str] = mapped_column(String(36))
    # Snapshot so later catalogue edits do not change this design.
    material_name: Mapped[str] = mapped_column(String(80))
    category: Mapped[str] = mapped_column(String(32))
    unit: Mapped[str] = mapped_column(String(32))
    material_rate: Mapped[float] = mapped_column(Float)
    labour_rate: Mapped[float] = mapped_column(Float)
    coverage: Mapped[float] = mapped_column(Float)
    wastage: Mapped[float] = mapped_column(Float)
    coats: Mapped[int] = mapped_column(Integer)
    tile_area: Mapped[float | None] = mapped_column(Float, nullable=True)
    preview_kind: Mapped[str] = mapped_column(String(16))
    color_hex: Mapped[str] = mapped_column(String(7))
    texture_key: Mapped[str | None] = mapped_column(String(32), nullable=True)

    design: Mapped[Design] = relationship(back_populates="assignments")
