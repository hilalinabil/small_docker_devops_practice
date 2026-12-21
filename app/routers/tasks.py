"""Task HTTP endpoints. Controllers translate HTTP <-> DTOs only."""

from uuid import UUID

from fastapi import APIRouter, Depends, status as http_status

from app.dependencies import get_task_service
from app.models.task import TaskStatus
from app.schemas.task import TaskCreate, TaskResponse, TaskUpdate
from app.services.task_service import TaskService

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post(
    "",
    response_model=TaskResponse,
    status_code=http_status.HTTP_201_CREATED,
    summary="Create a task",
)
def create_task(
    payload: TaskCreate,
    service: TaskService = Depends(get_task_service),
) -> TaskResponse:
    return TaskResponse.from_domain(service.create_task(payload))


@router.get(
    "",
    response_model=list[TaskResponse],
    summary="List tasks, optionally filtered by status",
)
def list_tasks(
    status: TaskStatus | None = None,
    service: TaskService = Depends(get_task_service),
) -> list[TaskResponse]:
    return [TaskResponse.from_domain(task) for task in service.list_tasks(status)]


@router.get(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Get a task by ID",
)
def get_task(
    task_id: UUID,
    service: TaskService = Depends(get_task_service),
) -> TaskResponse:
    return TaskResponse.from_domain(service.get_task(task_id))


@router.patch(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Edit a task's title, description, or status",
)
def update_task(
    task_id: UUID,
    payload: TaskUpdate,
    service: TaskService = Depends(get_task_service),
) -> TaskResponse:
    return TaskResponse.from_domain(service.update_task(task_id, payload))


@router.post(
    "/{task_id}/complete",
    response_model=TaskResponse,
    summary="Mark a task as completed",
)
def complete_task(
    task_id: UUID,
    service: TaskService = Depends(get_task_service),
) -> TaskResponse:
    return TaskResponse.from_domain(service.complete_task(task_id))


@router.delete(
    "/{task_id}",
    status_code=http_status.HTTP_204_NO_CONTENT,
    summary="Delete a task",
)
def delete_task(
    task_id: UUID,
    service: TaskService = Depends(get_task_service),
) -> None:
    service.delete_task(task_id)
