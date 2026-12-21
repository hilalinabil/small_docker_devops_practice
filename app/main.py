"""Application entrypoint: assembles routers, error mapping, and config.

Run locally with::

    uvicorn app.main:app --reload --port 8000
"""

from fastapi import FastAPI, Request, status as http_status
from fastapi.responses import JSONResponse

from app.config import Settings, get_settings
from app.routers import health, tasks
from app.services.exceptions import InvalidStatusTransitionError, TaskNotFoundError


def create_app(settings: Settings | None = None) -> FastAPI:
    """Application factory (handy for tests and multiple environments)."""
    settings = settings or get_settings()

    app = FastAPI(title=settings.app_name, version="1.0.0")
    app.state.settings = settings

    app.include_router(health.router)
    app.include_router(tasks.router)
    _register_exception_handlers(app)
    return app


def _register_exception_handlers(app: FastAPI) -> None:
    """Map service-layer exceptions to HTTP responses in one central place."""

    @app.exception_handler(TaskNotFoundError)
    async def _handle_not_found(
        request: Request, exc: TaskNotFoundError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=http_status.HTTP_404_NOT_FOUND,
            content={"detail": str(exc)},
        )

    @app.exception_handler(InvalidStatusTransitionError)
    async def _handle_invalid_transition(
        request: Request, exc: InvalidStatusTransitionError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=http_status.HTTP_409_CONFLICT,
            content={"detail": str(exc)},
        )


app = create_app()
