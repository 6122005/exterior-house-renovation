import shutil
from pathlib import Path

from app.config import Settings


def project_folder(settings: Settings, project_id: str) -> Path:
    return settings.data_dir / "uploads" / project_id


def absolute_path(settings: Settings, relative_path: str) -> Path:
    return settings.data_dir / relative_path


def remove_project_files(settings: Settings, project_id: str) -> None:
    folder = project_folder(settings, project_id)
    if folder.exists():
        shutil.rmtree(folder, ignore_errors=True)
