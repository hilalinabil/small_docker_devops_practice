"""Unit tests for the service layer (no HTTP involved)."""

from uuid import uuid4

import pytest

from app.models.task import TaskStatus
from app.repositories.task_repository import TaskRepository
from app.schemas.task import TaskCreate, TaskUpdate
from app.services.exceptions import InvalidStatusTransitionError, TaskNotFoundError
from app.services.task_service import TaskService


@pytest.fixture
def service() -> TaskService:
    return TaskService(TaskRepository())


def test_create_task_starts_pending_and_is_stored(service: TaskService) -> None:
    task = service.create_task(TaskCreate(title="Practice Docker"))

    assert task.status is TaskStatus.PENDING
    assert service.get_task(task.id) == task


def test_update_task_changes_only_supplied_fields(service: TaskService) -> None:
    task = service.create_task(TaskCreate(title="Old", description="Keep me"))

    updated = service.update_task(task.id, TaskUpdate(title="New"))

    assert updated.title == "New"
    assert updated.description == "Keep me"
    assert updated.status is TaskStatus.PENDING
    assert updated.id == task.id


def test_update_task_can_clear_description(service: TaskService) -> None:
    task = service.create_task(TaskCreate(title="Task", description="Remove me"))

    updated = service.update_task(task.id, TaskUpdate(description=None))

    assert updated.description is None


def test_update_task_applies_allowed_transition(service: TaskService) -> None:
    task = service.create_task(TaskCreate(title="Task"))

    updated = service.update_task(task.id, TaskUpdate(status=TaskStatus.IN_PROGRESS))

    assert updated.status is TaskStatus.IN_PROGRESS


def test_update_task_same_status_is_noop(service: TaskService) -> None:
    task = service.create_task(TaskCreate(title="Task"))

    updated = service.update_task(task.id, TaskUpdate(status=TaskStatus.PENDING))

    assert updated == task


@pytest.mark.parametrize(
    ("current", "target"),
    [
        (TaskStatus.COMPLETED, TaskStatus.PENDING),
        (TaskStatus.COMPLETED, TaskStatus.IN_PROGRESS),
        (TaskStatus.IN_PROGRESS, TaskStatus.PENDING),
    ],
)
def test_update_task_rejects_invalid_transition(
    service: TaskService, current: TaskStatus, target: TaskStatus
) -> None:
    task = service.create_task(TaskCreate(title="Task"))
    if current is not TaskStatus.PENDING:
        service.update_task(task.id, TaskUpdate(status=current))

    with pytest.raises(InvalidStatusTransitionError):
        service.update_task(task.id, TaskUpdate(status=target))


def test_complete_task_marks_completed_and_is_idempotent(service: TaskService) -> None:
    task = service.create_task(TaskCreate(title="Task"))

    completed = service.complete_task(task.id)
    again = service.complete_task(task.id)

    assert completed.status is TaskStatus.COMPLETED
    assert again == completed
    assert service.list_tasks(TaskStatus.COMPLETED) == [completed]


def test_list_tasks_filters_by_status(service: TaskService) -> None:
    first = service.create_task(TaskCreate(title="First"))
    second = service.complete_task(
        service.create_task(TaskCreate(title="Second")).id
    )

    assert service.list_tasks() == [first, second]
    assert service.list_tasks(TaskStatus.PENDING) == [first]
    assert service.list_tasks(TaskStatus.COMPLETED) == [second]


def test_missing_task_raises_not_found(service: TaskService) -> None:
    missing_id = uuid4()

    with pytest.raises(TaskNotFoundError):
        service.get_task(missing_id)
    with pytest.raises(TaskNotFoundError):
        service.update_task(missing_id, TaskUpdate(title="Nope"))
    with pytest.raises(TaskNotFoundError):
        service.complete_task(missing_id)
    with pytest.raises(TaskNotFoundError):
        service.delete_task(missing_id)


def test_delete_task_removes_it(service: TaskService) -> None:
    task = service.create_task(TaskCreate(title="Task"))

    service.delete_task(task.id)

    assert service.list_tasks() == []
    with pytest.raises(TaskNotFoundError):
        service.get_task(task.id)
