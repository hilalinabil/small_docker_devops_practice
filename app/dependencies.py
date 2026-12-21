"""FastAPI dependency providers wiring repositories into services."""

from functools import lru_cache

from fastapi import Depends

from app.repositories.task_repository import TaskRepository
from app.services.task_service import TaskService


@lru_cache
def get_task_repository() -> TaskRepository:
    """Return the process-wide in-memory task repository."""
    return TaskRepository()


def get_task_service(
    repository: TaskRepository = Depends(get_task_repository),
) -> TaskService:
    """Build a task service backed by the injected repository."""
    return TaskService(repository)
