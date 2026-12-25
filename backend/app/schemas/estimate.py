from pydantic import BaseModel, Field


class AssignmentRatesUpdate(BaseModel):
    region_id: str
    material_rate: float | None = None
    labour_rate: float | None = None
    coverage: float | None = None
    wastage: float | None = None
    coats: int | None = Field(default=None, ge=1)


class AssignmentRatesBatch(BaseModel):
    updates: list[AssignmentRatesUpdate]