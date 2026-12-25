from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import Settings, get_settings
from app.database import make_session_factory
from app.errors import AppError
from app.routes import designs, health, images, materials, projects, regions, scale


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    app = FastAPI(
        title="Exterior Planner",
        description=(
            "Plan an exterior house renovation from one photo. "
            "The X-Client-Id header separates browsers. It is not real authentication."
        ),
        version="0.2.0",
    )
    app.state.settings = settings
    app.state.session_factory = make_session_factory(settings)

    app.add_middleware(
        CORSMiddleware,
        allow_origin_regex=r"http://(localhost|127\.0\.0\.1)(:\d+)?",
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

    app.include_router(health.router)
    app.include_router(projects.router)
    app.include_router(images.router)
    app.include_router(regions.router)
    app.include_router(scale.router)
    app.include_router(materials.router)
    app.include_router(designs.router)
    return app


app = create_app()
