from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session

from src.database.session import get_db
from src.core.security import get_current_user
from src.database.models import User
from src.schemas.project import (
    ProjectCreate, ProjectUpdate, ProjectResponse, PaginatedProjectsResponse
)
from src.services.project_service import ProjectService

router = APIRouter(prefix="/api/projects", tags=["Projects"])


@router.get(
    "",
    response_model=PaginatedProjectsResponse,
    summary="List all projects for the authenticated user",
    description="Returns a paginated list of projects owned by the authenticated user.",
)
def list_projects(
    skip: int = Query(default=0, ge=0, description="Number of records to skip"),
    limit: int = Query(default=20, ge=1, le=100, description="Max records to return"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = ProjectService(db)
    projects, total = service.list_projects(
        owner_id=current_user.id, skip=skip, limit=limit
    )
    return PaginatedProjectsResponse(
        total=total, skip=skip, limit=limit, items=projects
    )


@router.post(
    "",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new project",
    description="Creates a new project associated with the authenticated user.",
)
def create_project(
    payload: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = ProjectService(db)
    project = service.create_project(
        name=payload.name,
        description=payload.description,
        owner_id=current_user.id,
    )
    return project


@router.get(
    "/{project_id}",
    response_model=ProjectResponse,
    summary="Get a specific project",
    description="Returns details of a project. Only the project owner can access it.",
)
def get_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = ProjectService(db)
    return service.get_project(project_id=project_id, requester_id=current_user.id)


@router.put(
    "/{project_id}",
    response_model=ProjectResponse,
    summary="Update a project",
    description="Updates name or description of a project. Only the owner can update.",
)
def update_project(
    project_id: int,
    payload: ProjectUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = ProjectService(db)
    return service.update_project(
        project_id=project_id,
        requester_id=current_user.id,
        name=payload.name,
        description=payload.description,
    )


@router.delete(
    "/{project_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a project",
    description="Deletes a project and all its associated tasks. Only the owner can delete.",
)
def delete_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = ProjectService(db)
    service.delete_project(project_id=project_id, requester_id=current_user.id)
