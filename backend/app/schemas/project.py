from pydantic import BaseModel, Field, field_validator


def _clean_name(value: str) -> str:
    value = value.strip()
    if not value:
        raise ValueError("Enter a project name.")
    return value


class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=80)

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        return _clean_name(value)


class ProjectUpdate(BaseModel):
    name: str = Field(min_length=1, max_length=80)

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        return _clean_name(value)


class ProjectOut(BaseModel):
    id: str
    name: str
    has_image: bool
    image_width: int | None
    image_height: int | None
    image_revision: int
    original_filename: str | None
    created_at: str
    updated_at: str


def project_to_out(project) -> ProjectOut:
    return ProjectOut(
        id=project.id,
        name=project.name,
        has_image=bool(project.processed_path),
        image_width=project.image_width,
        image_height=project.image_height,
        image_revision=project.image_revision or 0,
        original_filename=project.original_filename,
        created_at=project.created_at.isoformat(),
        updated_at=project.updated_at.isoformat(),
    )
