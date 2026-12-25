from pydantic import BaseModel

from app.schemas.region import PointIn


class ScaleUpdate(BaseModel):
    method: str
    real_length_feet: float | None = None
    points: list[PointIn] | None = None
    door_region_id: str | None = None
