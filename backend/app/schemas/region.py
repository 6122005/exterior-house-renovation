from pydantic import BaseModel, Field


class PointIn(BaseModel):
    x: float
    y: float


class RegionCreate(BaseModel):
    region_type: str
    label: str = ""
    points: list[PointIn] = Field(min_length=2)
    confirmed: bool = False


class RegionUpdate(BaseModel):
    region_type: str | None = None
    label: str | None = None
    points: list[PointIn] | None = None
    confirmed: bool | None = None


class RegionOut(BaseModel):
    id: str
    project_id: str
    region_type: str
    label: str
    kind: str
    opening: bool
    points: list[dict]
    confirmed: bool
    sort_order: int
    net_pixels: int | None
