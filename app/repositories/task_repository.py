"""Thread-safe in-memory task storage.

The repository knows nothing about HTTP or business rules. Swapping it for a
database-backed implementation later only requires matching this interface.
"""

from __future__ import annotations

from threading import Lock
from uuid import UUID

from app.models.task import Task, TaskStatus


class TaskRepository:
    """Dictionary-backed store keyed by task ID."""

    def __init__(self) -> None:
        self._tasks: dict[UUID, Task] = {}
        self._lock = Lock()

    def add(self, task: Task) -> Task:
        with self._lock:
            self._tasks[task.id] = task
        return task

    def get(self, task_id: UUID) -> Task | None:
        with self._lock:
            return self._tasks.get(task_id)

    def list(self, status: TaskStatus | None = None) -> list[Task]:
        with self._lock:
            tasks = list(self._tasks.values())
        if status is not None:
            tasks = [task for task in tasks if task.status is status]
        return tasks

    def save(self, task: Task) -> Task:
        """Persist an updated task; raises ``KeyError`` if it does not exist."""
        with self._lock:
            if task.id not in self._tasks:
                raise KeyError(task.id)
            self._tasks[task.id] = task
        return task

    def delete(self, task_id: UUID) -> bool:
        """Remove a task, returning ``True`` if it existed."""
        with self._lock:
            return self._tasks.pop(task_id, None) is not None

    def clear(self) -> None:
        """Drop every stored task (used by tests and local resets)."""
        with self._lock:
            self._tasks.clear()
