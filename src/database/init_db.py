import logging
from sqlalchemy.orm import Session
from src.database.models import Base
from src.database.session import engine, SessionLocal
from src.database.repository import UserRepository, ProjectRepository, TaskRepository
from src.core.security import hash_password
from src.database.models import TaskStatus

logger = logging.getLogger(__name__)


def create_tables() -> None:
    """Create all database tables."""
    logger.info("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created successfully.")


def seed_database(db: Session) -> None:
    """Seed the database with initial test data."""
    user_repo = UserRepository(db)

    # Seed test user
    test_email = "testuser@example.com"
    if not user_repo.email_exists(test_email):
        logger.info(f"Seeding test user: {test_email}")
        user = user_repo.create_user(
            email=test_email,
            hashed_password=hash_password("TestPassword123!"),
        )

        # Seed test project
        project_repo = ProjectRepository(db)
        project = project_repo.create_project(
            name="Sample Project",
            description="This is an auto-seeded sample project for testing.",
            owner_id=user.id,
        )

        # Seed sample tasks
        task_repo = TaskRepository(db)
        task_repo.create_task(
            title="Set up project structure",
            description="Initialize repository and folder structure.",
            status=TaskStatus.DONE,
            project_id=project.id,
        )
        task_repo.create_task(
            title="Implement authentication",
            description="Add JWT-based login and registration endpoints.",
            status=TaskStatus.IN_PROGRESS,
            project_id=project.id,
        )
        task_repo.create_task(
            title="Write unit tests",
            description="Cover all service layer logic with pytest.",
            status=TaskStatus.TODO,
            project_id=project.id,
        )
        logger.info("Database seeding complete.")
    else:
        logger.info("Database already seeded; skipping.")


def init_db() -> None:
    """Initialize database: create tables and seed data."""
    create_tables()
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
