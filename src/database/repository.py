from typing import Optional, List
from sqlalchemy.orm import Session
from src.database.models import User, Project, Task, TaskStatus
import datetime


# ─────────────────────────────────────────────
# User Repository
# ─────────────────────────────────────────────

class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_user(self, email: str, hashed_password: str) -> User:
        user = User(email=email, hashed_password=hashed_password)
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def get_user_by_email(self, email: str) -> Optional[User]:
        return self.db.query(User).filter(User.email == email).first()

    def get_user_by_id(self, user_id: int) -> Optional[User]:
        return self.db.query(User).filter(User.id == user_id).first()

    def email_exists(self, email: str) -> bool:
        return self.db.query(User.id).filter(User.email == email).first() is not None


# ─────────────────────────────────────────────
# Project Repository
# ─────────────────────────────────────────────

class ProjectRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_project(self, name: str, description: Optional[str], owner_id: int) -> Project:
        project = Project(name=name, description=description, owner_id=owner_id)
        self.db.add(project)
        self.db.commit()
        self.db.refresh(project)
        return project

    def get_project_by_id(self, project_id: int) -> Optional[Project]:
        return self.db.query(Project).filter(Project.id == project_id).first()

    def list_projects_by_owner(
        self, owner_id: int, skip: int = 0, limit: int = 20
    ) -> List[Project]:
        return (
            self.db.query(Project)
            .filter(Project.owner_id == owner_id)
            .order_by(Project.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def count_projects_by_owner(self, owner_id: int) -> int:
        return self.db.query(Project).filter(Project.owner_id == owner_id).count()

    def update_project(
        self,
        project: Project,
        name: Optional[str] = None,
        description: Optional[str] = None,
    ) -> Project:
        if name is not None:
            project.name = name
        if description is not None:
            project.description = description
        self.db.commit()
        self.db.refresh(project)
        return project

    def delete_project(self, project: Project) -> None:
        self.db.delete(project)
        self.db.commit()


# ─────────────────────────────────────────────
# Task Repository
# ─────────────────────────────────────────────

class TaskRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_task(
        self,
        title: str,
        project_id: int,
        description: Optional[str] = None,
        status: TaskStatus = TaskStatus.TODO,
        due_date: Optional[datetime.datetime] = None,
    ) -> Task:
        task = Task(
            title=title,
            description=description,
            status=status,
            due_date=due_date,
            project_id=project_id,
        )
        self.db.add(task)
        self.db.commit()
        self.db.refresh(task)
        return task

    def get_task_by_id(self, task_id: int) -> Optional[Task]:
        return self.db.query(Task).filter(Task.id == task_id).first()

    def list_tasks_by_project(
        self, project_id: int, skip: int = 0, limit: int = 50
    ) -> List[Task]:
        return (
            self.db.query(Task)
            .filter(Task.project_id == project_id)
            .order_by(Task.created_at.asc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def update_task(
        self,
        task: Task,
        title: Optional[str] = None,
        description: Optional[str] = None,
        status: Optional[TaskStatus] = None,
        due_date: Optional[datetime.datetime] = None,
    ) -> Task:
        if title is not None:
            task.title = title
        if description is not None:
            task.description = description
        if status is not None:
            task.status = status
        if due_date is not None:
            task.due_date = due_date
        self.db.commit()
        self.db.refresh(task)
        return task

    def delete_task(self, task: Task) -> None:
        self.db.delete(task)
        self.db.commit()
