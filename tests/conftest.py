"""Shared pytest fixtures."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.dependencies import get_task_repository
from app.main import create_app
from app.repositories.task_repository import TaskRepository


@pytest.fixture
def repository() -> TaskRepository:
    """Fresh isolated in-memory storage for every test."""
    return TaskRepository()


@pytest.fixture
def client(repository: TaskRepository) -> Iterator[TestClient]:
    """TestClient whose app uses the per-test repository."""
    app = create_app()
    app.dependency_overrides[get_task_repository] = lambda: repository
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
