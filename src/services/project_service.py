from typing import Optional, List
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from src.database.repository import ProjectRepository
from src.database.models import Project


class ProjectService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = ProjectRepository(db)

    def create_project(
        self, name: str, description: Optional[str], owner_id: int
    ) -> Project:
        return self.repo.create_project(
            name=name, description=description, owner_id=owner_id
        )

    def get_project(self, project_id: int, requester_id: int) -> Project:
        """Fetch project by ID; enforces ownership."""
        project = self.repo.get_project_by_id(project_id)
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Project with id {project_id} not found.",
            )
        if project.owner_id != requester_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not the owner of this project.",
            )
        return project

    def list_projects(
        self, owner_id: int, skip: int = 0, limit: int = 20
    ) -> tuple[List[Project], int]:
        projects = self.repo.list_projects_by_owner(owner_id, skip=skip, limit=limit)
        total = self.repo.count_projects_by_owner(owner_id)
        return projects, total

    def update_project(
        self,
        project_id: int,
        requester_id: int,
        name: Optional[str] = None,
        description: Optional[str] = None,
    ) -> Project:
        project = self.get_project(project_id, requester_id)
        return self.repo.update_project(project, name=name, description=description)

    def delete_project(self, project_id: int, requester_id: int) -> None:
        project = self.get_project(project_id, requester_id)
        self.repo.delete_project(project)
