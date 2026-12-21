"""Service-layer exceptions, translated to HTTP status codes in ``app.main``."""

from __future__ import annotations

from uuid import UUID

from app.models.task import TaskStatus


class TaskNotFoundError(Exception):
    """Raised when a task ID does not exist."""

    def __init__(self, task_id: UUID) -> None:
        super().__init__(f"Task {task_id} was not found")
        self.task_id = task_id


class InvalidStatusTransitionError(Exception):
    """Raised when a requested status change is not allowed."""

    def __init__(self, current: TaskStatus, target: TaskStatus) -> None:
        super().__init__(
            f"Cannot change status from {current.value} to {target.value}"
        )
        self.current = current
        self.target = target
