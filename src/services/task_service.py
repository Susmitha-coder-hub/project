from typing import Optional, List
import datetime
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from src.database.repository import TaskRepository, ProjectRepository
from src.database.models import Task, TaskStatus


class TaskService:
    def __init__(self, db: Session):
        self.db = db
        self.task_repo = TaskRepository(db)
        self.project_repo = ProjectRepository(db)

    def _verify_project_ownership(self, project_id: int, requester_id: int):
        """Ensure the project exists and belongs to requester."""
        project = self.project_repo.get_project_by_id(project_id)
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

    def create_task(
        self,
        project_id: int,
        requester_id: int,
        title: str,
        description: Optional[str] = None,
        status: TaskStatus = TaskStatus.TODO,
        due_date: Optional[datetime.datetime] = None,
    ) -> Task:
        self._verify_project_ownership(project_id, requester_id)
        return self.task_repo.create_task(
            title=title,
            description=description,
            status=status,
            due_date=due_date,
            project_id=project_id,
        )

    def list_tasks(
        self,
        project_id: int,
        requester_id: int,
        skip: int = 0,
        limit: int = 50,
    ) -> List[Task]:
        self._verify_project_ownership(project_id, requester_id)
        return self.task_repo.list_tasks_by_project(project_id, skip=skip, limit=limit)

    def get_task(self, task_id: int, requester_id: int) -> Task:
        task = self.task_repo.get_task_by_id(task_id)
        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Task with id {task_id} not found.",
            )
        # Verify ownership via project
        project = self.project_repo.get_project_by_id(task.project_id)
        if not project or project.owner_id != requester_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to access this task.",
            )
        return task

    def update_task(
        self,
        task_id: int,
        requester_id: int,
        title: Optional[str] = None,
        description: Optional[str] = None,
        task_status: Optional[TaskStatus] = None,
        due_date: Optional[datetime.datetime] = None,
    ) -> Task:
        task = self.get_task(task_id, requester_id)
        return self.task_repo.update_task(
            task,
            title=title,
            description=description,
            status=task_status,
            due_date=due_date,
        )

    def delete_task(self, task_id: int, requester_id: int) -> None:
        task = self.get_task(task_id, requester_id)
        self.task_repo.delete_task(task)
