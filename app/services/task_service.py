"""Business logic for tasks: creation, status transitions, and lookups."""

from __future__ import annotations

from dataclasses import replace
from uuid import UUID

from app.models.task import Task, TaskStatus
from app.repositories.task_repository import TaskRepository
from app.schemas.task import TaskCreate, TaskUpdate
from app.services.exceptions import InvalidStatusTransitionError, TaskNotFoundError

# Forward-only workflow: PENDING -> IN_PROGRESS -> COMPLETED.
# COMPLETED is terminal. Setting a task to its current status is a no-op.
ALLOWED_TRANSITIONS: dict[TaskStatus, frozenset[TaskStatus]] = {
    TaskStatus.PENDING: frozenset({TaskStatus.IN_PROGRESS, TaskStatus.COMPLETED}),
    TaskStatus.IN_PROGRESS: frozenset({TaskStatus.COMPLETED}),
    TaskStatus.COMPLETED: frozenset(),
}


class TaskService:
    """Coordinates the repository and enforces task rules."""

    def __init__(self, repository: TaskRepository) -> None:
        self._repository = repository

    def create_task(self, data: TaskCreate) -> Task:
        task = Task.create(title=data.title, description=data.description)
        return self._repository.add(task)

    def list_tasks(self, status: TaskStatus | None = None) -> list[Task]:
        return self._repository.list(status)

    def get_task(self, task_id: UUID) -> Task:
        return self._get_or_raise(task_id)

    def update_task(self, task_id: UUID, data: TaskUpdate) -> Task:
        task = self._get_or_raise(task_id)

        changes: dict[str, object] = {}
        if "title" in data.model_fields_set and data.title is not None:
            changes["title"] = data.title
        if "description" in data.model_fields_set:
            changes["description"] = data.description
        if data.status is not None and data.status is not task.status:
            self._ensure_transition(task.status, data.status)
            changes["status"] = data.status

        return self._repository.save(replace(task, **changes))

    def complete_task(self, task_id: UUID) -> Task:
        task = self._get_or_raise(task_id)
        if task.status is TaskStatus.COMPLETED:
            return task

        self._ensure_transition(task.status, TaskStatus.COMPLETED)
        return self._repository.save(replace(task, status=TaskStatus.COMPLETED))

    def delete_task(self, task_id: UUID) -> None:
        if not self._repository.delete(task_id):
            raise TaskNotFoundError(task_id)

    def _get_or_raise(self, task_id: UUID) -> Task:
        task = self._repository.get(task_id)
        if task is None:
            raise TaskNotFoundError(task_id)
        return task

    @staticmethod
    def _ensure_transition(current: TaskStatus, target: TaskStatus) -> None:
        if target not in ALLOWED_TRANSITIONS[current]:
            raise InvalidStatusTransitionError(current, target)
