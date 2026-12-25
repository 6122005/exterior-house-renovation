from datetime import datetime

from sqlalchemy import DateTime, Float, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Project(Base):
    __tablename__ = "projects"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    # The browser sends this. It separates projects, but it is not a login.
    client_id: Mapped[str] = mapped_column(String(36), index=True)
    name: Mapped[str] = mapped_column(String(80))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    original_filename: Mapped[str | None] = mapped_column(String(120), nullable=True)
    original_path: Mapped[str | None] = mapped_column(String(255), nullable=True)
    processed_path: Mapped[str | None] = mapped_column(String(255), nullable=True)
    image_width: Mapped[int | None] = mapped_column(Integer, nullable=True)
    image_height: Mapped[int | None] = mapped_column(Integer, nullable=True)
    image_revision: Mapped[int] = mapped_column(Integer, default=0)

    # scale = real feet / pixel length of the reference line.
    scale_feet_per_pixel: Mapped[float | None] = mapped_column(Float, nullable=True)
    scale_method: Mapped[str | None] = mapped_column(String(32), nullable=True)
    scale_reference_feet: Mapped[float | None] = mapped_column(Float, nullable=True)
    scale_reference_pixels: Mapped[float | None] = mapped_column(Float, nullable=True)
    scale_points: Mapped[list | None] = mapped_column(JSON, nullable=True)
    scale_door_region_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    active_design_id: Mapped[str | None] = mapped_column(String(36), nullable=True)

    regions: Mapped[list["Region"]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
    )
    designs: Mapped[list["Design"]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
    )
