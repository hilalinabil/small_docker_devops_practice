"""Health endpoint for Docker HEALTHCHECK and CI/CD smoke tests."""

from fastapi import APIRouter, Request

from app.config import Settings

router = APIRouter(tags=["health"])


@router.get("/health", summary="Service health probe")
def health_check(request: Request) -> dict[str, str]:
    settings: Settings = request.app.state.settings
    return {"status": "ok", "environment": settings.app_env}
