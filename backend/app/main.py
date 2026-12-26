import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.config import Settings, get_settings
from app.database import make_session_factory, run_sample_seed_if_enabled
from app.errors import AppError
from app.routes import designs, health, images, materials, projects, regions, scale

APP_VERSION = "1.0.0"
logger = logging.getLogger(__name__)


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        # Seed demo project after the server is up so PaaS health checks pass (Render, etc.).
        factory = app.state.session_factory
        app_settings = app.state.settings
        if app_settings.seed_sample_project:
            asyncio.create_task(asyncio.to_thread(run_sample_seed_if_enabled, app_settings, factory))
        yield

    app = FastAPI(
        title="Exterior Planner",
        description=(
            "Plan an exterior house renovation from one photo. "
            "The X-Client-Id header separates browsers. It is not real authentication."
        ),
        version=APP_VERSION,
        lifespan=lifespan,
    )
    app.state.settings = settings
    app.state.version = APP_VERSION
    app.state.session_factory = make_session_factory(settings)

    app.add_middleware(
        CORSMiddleware,
        allow_origin_regex=settings.cors_allow_origin_regex,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.exception_handler(AppError)
    async def app_error_handler(_request: Request, exc: AppError):
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})

    @app.exception_handler(RequestValidationError)
    async def validation_handler(_request: Request, exc: RequestValidationError):
        parts = []
        for error in exc.errors():
            message = str(error.get("msg", "Invalid value"))
            parts.append(message.removeprefix("Value error, "))
        text = " ".join(parts) if parts else "Check the form and try again."
        return JSONResponse(status_code=422, content={"detail": text})

    @app.exception_handler(Exception)
    async def unexpected_handler(_request: Request, exc: Exception):
        logger.exception("Unhandled error: %s", exc)
        return JSONResponse(
            status_code=500,
            content={"detail": "Something went wrong on the server. Try again in a moment."},
        )

    app.include_router(health.router)
    app.include_router(projects.router)
    app.include_router(images.router)
    app.include_router(regions.router)
    app.include_router(scale.router)
    app.include_router(materials.router)
    app.include_router(designs.router)

    if settings.serve_frontend:
        app.mount(
            "/",
            StaticFiles(directory=settings.static_dir, html=True),
            name="frontend",
        )

    return app


app = create_app()