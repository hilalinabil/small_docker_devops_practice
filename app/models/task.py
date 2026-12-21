"""Task domain model and status enum."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from uuid import UUID, uuid4


class TaskStatus(str, Enum):
    """Lifecycle states of a task."""

    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"


@dataclass(frozen=True)
class Task:
    """Immutable domain entity.

    Immutability keeps stored objects safe to share between threads and forces
    every change to produce a new instance via ``dataclasses.replace`` in the
    service layer, where transition rules are enforced.
    """

    id: UUID
    title: str
    description: str | None
    status: TaskStatus

    @classmethod
    def create(cls, title: str, description: str | None = None) -> Task:
        """Build a new task in the initial ``PENDING`` state."""
        return cls(
            id=uuid4(),
            title=title,
            description=description,
            status=TaskStatus.PENDING,
        )
