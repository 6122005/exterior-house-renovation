from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

from app.config import Settings
from app.models import Base


def make_engine(settings: Settings):
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    engine = create_engine(
        settings.database_url,
        connect_args={"check_same_thread": False},
    )

    @event.listens_for(engine, "connect")
    def _enable_foreign_keys(dbapi_connection, _connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(engine)
    _add_missing_columns(engine)
    return engine


def _columns(engine, table: str) -> set[str]:
    with engine.connect() as connection:
        rows = connection.exec_driver_sql(f"PRAGMA table_info({table})").fetchall()
    return {row[1] for row in rows}


def _add_missing_columns(engine) -> None:
    """Add columns to databases created in earlier phases."""
    project_columns = {
        "scale_feet_per_pixel": "FLOAT",
        "scale_method": "VARCHAR(32)",
        "scale_reference_feet": "FLOAT",
        "scale_reference_pixels": "FLOAT",
        "scale_points": "JSON",
        "scale_door_region_id": "VARCHAR(36)",
        "active_design_id": "VARCHAR(36)",
    }
    region_columns = {"manual_value": "FLOAT"}
    with engine.begin() as connection:
        existing_projects = _columns(engine, "projects")
        for name, ddl in project_columns.items():
            if name not in existing_projects:
                connection.exec_driver_sql(f"ALTER TABLE projects ADD COLUMN {name} {ddl}")
        existing_regions = _columns(engine, "regions")
        for name, ddl in region_columns.items():
            if name not in existing_regions:
                connection.exec_driver_sql(f"ALTER TABLE regions ADD COLUMN {name} {ddl}")
        design_columns = {
            "estimate_data": "JSON",
            "estimate_revision": "INTEGER DEFAULT 0",
        }
        existing_designs = _columns(engine, "designs")
        for name, ddl in design_columns.items():
            if name not in existing_designs:
                connection.exec_driver_sql(f"ALTER TABLE designs ADD COLUMN {name} {ddl}")


def make_session_factory(settings: Settings):
    engine = make_engine(settings)
    factory = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
    db = factory()
    try:
        from app.services.material_service import seed_materials

        seed_materials(db, settings)
    finally:
        db.close()
    return factory


def run_sample_seed_if_enabled(settings: Settings, factory) -> None:
    """Rebuild demo project (OpenCV preview). Can take tens of seconds on small hosts."""
    if not settings.seed_sample_project:
        return
    from app.services.sample_project_service import recreate_sample_project

    db = factory()
    try:
        recreate_sample_project(db, settings)
    finally:
        db.close()
