"""
Unit tests for ProjectService — tests business logic with in-memory SQLite.
"""
import pytest
from fastapi import HTTPException

from src.services.project_service import ProjectService
from src.database.repository import UserRepository
from src.core.security import hash_password


class TestProjectServiceCreate:
    def test_create_project_success(self, db_session, test_user):
        service = ProjectService(db_session)
        project = service.create_project(
            name="My Project", description="A description", owner_id=test_user.id
        )
        assert project.id is not None
        assert project.name == "My Project"
        assert project.description == "A description"
        assert project.owner_id == test_user.id

    def test_create_project_without_description(self, db_session, test_user):
        service = ProjectService(db_session)
        project = service.create_project(
            name="No Desc Project", description=None, owner_id=test_user.id
        )
        assert project.description is None


class TestProjectServiceGet:
    def test_get_project_by_owner_success(self, db_session, test_user, test_project):
        service = ProjectService(db_session)
        found = service.get_project(
            project_id=test_project.id, requester_id=test_user.id
        )
        assert found.id == test_project.id

    def test_get_project_not_found_raises_404(self, db_session, test_user):
        service = ProjectService(db_session)
        with pytest.raises(HTTPException) as exc_info:
            service.get_project(project_id=9999, requester_id=test_user.id)
        assert exc_info.value.status_code == 404

    def test_get_project_wrong_owner_raises_403(self, db_session, test_project):
        # Create a second user
        repo = UserRepository(db_session)
        other_user = repo.create_user(
            email="other@example.com",
            hashed_password=hash_password("OtherPass1!"),
        )
        service = ProjectService(db_session)
        with pytest.raises(HTTPException) as exc_info:
            service.get_project(
                project_id=test_project.id, requester_id=other_user.id
            )
        assert exc_info.value.status_code == 403


class TestProjectServiceList:
    def test_list_projects_returns_owned_only(self, db_session, test_user):
        # Create another user with their own project
        repo = UserRepository(db_session)
        other = repo.create_user("other2@example.com", hash_password("Pass123!"))
        service = ProjectService(db_session)
        service.create_project("Project A", "desc", test_user.id)
        service.create_project("Project B", "desc", test_user.id)
        service.create_project("Other Project", "desc", other.id)

        projects, total = service.list_projects(owner_id=test_user.id)
        assert total == 2
        assert all(p.owner_id == test_user.id for p in projects)


class TestProjectServiceUpdate:
    def test_update_project_name(self, db_session, test_user, test_project):
        service = ProjectService(db_session)
        updated = service.update_project(
            project_id=test_project.id,
            requester_id=test_user.id,
            name="Updated Name",
        )
        assert updated.name == "Updated Name"

    def test_update_project_wrong_owner_raises_403(self, db_session, test_project):
        repo = UserRepository(db_session)
        other = repo.create_user("other3@example.com", hash_password("Pass123!"))
        service = ProjectService(db_session)
        with pytest.raises(HTTPException) as exc_info:
            service.update_project(
                project_id=test_project.id, requester_id=other.id, name="Hijack"
            )
        assert exc_info.value.status_code == 403


class TestProjectServiceDelete:
    def test_delete_project_success(self, db_session, test_user, test_project):
        service = ProjectService(db_session)
        service.delete_project(
            project_id=test_project.id, requester_id=test_user.id
        )
        with pytest.raises(HTTPException) as exc_info:
            service.get_project(
                project_id=test_project.id, requester_id=test_user.id
            )
        assert exc_info.value.status_code == 404

    def test_delete_project_wrong_owner_raises_403(self, db_session, test_project):
        repo = UserRepository(db_session)
        other = repo.create_user("other4@example.com", hash_password("Pass123!"))
        service = ProjectService(db_session)
        with pytest.raises(HTTPException) as exc_info:
            service.delete_project(
                project_id=test_project.id, requester_id=other.id
            )
        assert exc_info.value.status_code == 403
