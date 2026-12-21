"""Request/response DTOs for the task endpoints."""

from __future__ import annotations

from typing import Annotated
from uuid import UUID

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, model_validator

from app.models.task import Task, TaskStatus


def _normalise_title(value: str) -> str:
    value = value.strip()
    if not value:
        raise ValueError("title must not be empty or whitespace")
    return value


Title = Annotated[
    str, Field(min_length=1, max_length=200), AfterValidator(_normalise_title)
]
Description = Annotated[str, Field(max_length=2000)]


class TaskCreate(BaseModel):
    """Payload for creating a task. New tasks always start as ``PENDING``."""

    title: Title
    description: Description | None = None


class TaskUpdate(BaseModel):
    """Partial update payload; omitted fields are left untouched.

    ``description`` may be sent as ``null`` to clear it. ``title`` and
    ``status`` may not be ``null`` when provided.
    """

    title: Title | None = None
    description: Description | None = None
    status: TaskStatus | None = None

    @model_validator(mode="after")
    def _validate_payload(self) -> TaskUpdate:
        if not self.model_fields_set:
            raise ValueError("at least one field must be provided")
        if "title" in self.model_fields_set and self.title is None:
            raise ValueError("title cannot be null")
        if "status" in self.model_fields_set and self.status is None:
            raise ValueError("status cannot be null")
        return self


class TaskResponse(BaseModel):
    """Public representation of a task."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    description: str | None
    status: TaskStatus

    @classmethod
    def from_domain(cls, task: Task) -> TaskResponse:
        """Map an internal domain entity to the public DTO."""
        return cls.model_validate(task, from_attributes=True)
