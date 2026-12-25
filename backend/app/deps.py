from collections.abc import Generator

from fastapi import Header, Request
from sqlalchemy.orm import Session

from app.config import Settings
from app.errors import AppError


def get_db(request: Request) -> Generator[Session, None, None]:
    db = request.app.state.session_factory()
    try:
        yield db
    finally:
        db.close()


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


def require_client_id(x_client_id: str | None = Header(default=None)) -> str:
    """Browser-generated id. This is not authentication."""
    if not x_client_id:
        raise AppError("Missing X-Client-Id header.", status_code=400)
    try:
        import uuid

        uuid.UUID(x_client_id)
    except ValueError as exc:
        raise AppError("X-Client-Id must be a UUID.", status_code=400) from exc
    return x_client_id
