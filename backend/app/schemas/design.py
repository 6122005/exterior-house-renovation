from pydantic import BaseModel, Field


class DesignCreate(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    copy_from_id: str | None = None


class AssignmentIn(BaseModel):
    region_id: str
    material_id: str | None = None


class AssignmentList(BaseModel):
    assignments: list[AssignmentIn]
