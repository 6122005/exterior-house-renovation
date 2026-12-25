from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Region(Base):
    __tablename__ = "regions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    project_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("projects.id", ondelete="CASCADE"),
        index=True,
    )
    region_type: Mapped[str] = mapped_column(String(32))
    label: Mapped[str] = mapped_column(String(60))
    # Points are pixels on the processed photo: [{"x": 10.0, "y": 20.0}, ...]
    points: Mapped[list] = mapped_column(JSON)
    confirmed: Mapped[bool] = mapped_column(Boolean, default=False)
    # Higher sort_order was drawn later. Later surfaces win overlapping pixels.
    sort_order: Mapped[int] = mapped_column(Integer)
    # Optional homeowner override in sq ft or running ft.
    manual_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    project: Mapped["Project"] = relationship(back_populates="regions")
