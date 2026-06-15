"""
Shared pytest fixtures used across unit and integration tests.
Uses SQLite in-memory database (via env override) to avoid requiring a live PostgreSQL instance.
"""
import pytest
import os

# Override settings BEFORE importing any app modules so they pick up SQLite
os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["SECRET_KEY"] = "test-secret-key-for-testing-only"
os.environ["DEBUG"] = "false"

# Now import app modules (they will see the overridden env vars)
from src.database.models import Base
from src.database.session import engine, SessionLocal, get_db
from src.main import app
from src.database.repository import UserRepository, ProjectRepository, TaskRepository
from src.core.security import hash_password
from fastapi.testclient import TestClient


@pytest.fixture(scope="function", autouse=True)
def setup_database():
    """Create tables before each test and drop after."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def db_session():
    """Provide a fresh database session per test."""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture(scope="function")
def client(db_session):
    """TestClient with DB dependency overridden to use the test session."""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def test_user_data():
    return {"email": "john@example.com", "password": "SecurePass123!"}


@pytest.fixture
def test_user(db_session, test_user_data):
    """Create and return a seeded test user."""
    repo = UserRepository(db_session)
    return repo.create_user(
        email=test_user_data["email"],
        hashed_password=hash_password(test_user_data["password"]),
    )


@pytest.fixture
def auth_headers(client, test_user_data, test_user):
    """Return Authorization headers for the test user."""
    resp = client.post("/api/auth/login", json=test_user_data)
    assert resp.status_code == 200
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def test_project(db_session, test_user):
    """Create and return a seeded project owned by test_user."""
    repo = ProjectRepository(db_session)
    return repo.create_project(
        name="Test Project",
        description="A project for testing",
        owner_id=test_user.id,
    )


@pytest.fixture
def test_task(db_session, test_project):
    """Create and return a seeded task in test_project."""
    repo = TaskRepository(db_session)
    return repo.create_task(
        title="Test Task",
        description="A task for testing",
        project_id=test_project.id,
    )
