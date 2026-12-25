from fastapi import APIRouter, Request

from app.services.sample_project_service import SAMPLE_CLIENT_ID, SAMPLE_PROJECT_ID

router = APIRouter(tags=["health"])


@router.get("/api/health")
def health(request: Request):
    settings = request.app.state.settings
    return {
        "status": "ok",
        "version": getattr(request.app.state, "version", "unknown"),
        "sample_project": {
            "project_id": SAMPLE_PROJECT_ID,
            "client_id": SAMPLE_CLIENT_ID,
        },
        "ai_preview_configured": settings.ai_preview_configured,
        "serves_frontend": settings.serve_frontend,
    }