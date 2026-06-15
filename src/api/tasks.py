from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from typing import List

from src.database.session import get_db
from src.core.security import get_current_user
from src.database.models import User
from src.schemas.task import TaskCreate, TaskUpdate, TaskResponse
from src.services.task_service import TaskService

# Router for /api/projects/{projectId}/tasks
project_tasks_router = APIRouter(
    prefix="/api/projects",
    tags=["Tasks"],
)

# Router for /api/tasks/{id}
tasks_router = APIRouter(
    prefix="/api/tasks",
    tags=["Tasks"],
)


@project_tasks_router.get(
    "/{project_id}/tasks",
    response_model=List[TaskResponse],
    summary="List tasks in a project",
    description="Returns all tasks for a project. Requires project ownership.",
)
def list_tasks(
    project_id: int,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = TaskService(db)
    return service.list_tasks(
        project_id=project_id, requester_id=current_user.id, skip=skip, limit=limit
    )


@project_tasks_router.post(
    "/{project_id}/tasks",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a task in a project",
    description="Creates a new task for the specified project. Requires project ownership.",
)
def create_task(
    project_id: int,
    payload: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = TaskService(db)
    return service.create_task(
        project_id=project_id,
        requester_id=current_user.id,
        title=payload.title,
        description=payload.description,
        status=payload.status,
        due_date=payload.due_date,
    )


@tasks_router.get(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Get a specific task",
    description="Returns details of a task. User must own the parent project.",
)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = TaskService(db)
    return service.get_task(task_id=task_id, requester_id=current_user.id)


@tasks_router.put(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Update a task",
    description="Updates title, description, status or due date of a task. Requires project ownership.",
)
def update_task(
    task_id: int,
    payload: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = TaskService(db)
    return service.update_task(
        task_id=task_id,
        requester_id=current_user.id,
        title=payload.title,
        description=payload.description,
        task_status=payload.status,
        due_date=payload.due_date,
    )


@tasks_router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a task",
    description="Deletes a specific task. Requires ownership of the parent project.",
)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = TaskService(db)
    service.delete_task(task_id=task_id, requester_id=current_user.id)
