from pydantic import BaseModel


class MaterialUpdate(BaseModel):
    material_rate: float | None = None
    labour_rate: float | None = None
    coverage: float | None = None
    wastage: float | None = None
    coats: int | None = None
    description: str | None = None
