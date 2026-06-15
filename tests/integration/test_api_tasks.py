"""
Integration tests for task endpoints:
  - GET/POST /api/projects/{projectId}/tasks
  - GET/PUT/DELETE /api/tasks/{id}
"""
import pytest


class TestCreateTask:
    def test_create_task_success(self, client, auth_headers, test_project):
        resp = client.post(
            f"/api/projects/{test_project.id}/tasks",
            json={"title": "My Task", "description": "Do something", "status": "TODO"},
            headers=auth_headers,
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["title"] == "My Task"
        assert data["status"] == "TODO"
        assert data["project_id"] == test_project.id

    def test_create_task_in_progress(self, client, auth_headers, test_project):
        resp = client.post(
            f"/api/projects/{test_project.id}/tasks",
            json={"title": "WIP Task", "status": "IN_PROGRESS"},
            headers=auth_headers,
        )
        assert resp.status_code == 201
        assert resp.json()["status"] == "IN_PROGRESS"

    def test_create_task_project_not_found(self, client, auth_headers):
        resp = client.post(
            "/api/projects/99999/tasks",
            json={"title": "Orphan Task"},
            headers=auth_headers,
        )
        assert resp.status_code == 404

    def test_create_task_cross_user_forbidden(self, client, auth_headers, test_project):
        client.post("/api/auth/register", json={
            "email": "tasker@example.com", "password": "TaskerPass1!"
        })
        login = client.post("/api/auth/login", json={
            "email": "tasker@example.com", "password": "TaskerPass1!"
        })
        other_headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
        resp = client.post(
            f"/api/projects/{test_project.id}/tasks",
            json={"title": "Intruder Task"},
            headers=other_headers,
        )
        assert resp.status_code == 403

    def test_create_task_missing_title_returns_422(self, client, auth_headers, test_project):
        resp = client.post(
            f"/api/projects/{test_project.id}/tasks",
            json={"description": "no title"},
            headers=auth_headers,
        )
        assert resp.status_code == 422


class TestListTasks:
    def test_list_tasks_returns_all_in_project(self, client, auth_headers, test_project):
        # Create 3 tasks
        for i in range(3):
            client.post(
                f"/api/projects/{test_project.id}/tasks",
                json={"title": f"Task {i}"},
                headers=auth_headers,
            )
        resp = client.get(
            f"/api/projects/{test_project.id}/tasks", headers=auth_headers
        )
        assert resp.status_code == 200
        tasks = resp.json()
        assert len(tasks) == 3

    def test_list_tasks_unauthenticated(self, client, test_project):
        resp = client.get(f"/api/projects/{test_project.id}/tasks")
        assert resp.status_code in (401, 403)


class TestGetTask:
    def test_get_task_success(self, client, auth_headers, test_task):
        resp = client.get(f"/api/tasks/{test_task.id}", headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["id"] == test_task.id

    def test_get_task_not_found(self, client, auth_headers):
        resp = client.get("/api/tasks/99999", headers=auth_headers)
        assert resp.status_code == 404

    def test_get_task_cross_user_forbidden(self, client, auth_headers, test_task):
        client.post("/api/auth/register", json={
            "email": "reader@example.com", "password": "ReaderPass1!"
        })
        login = client.post("/api/auth/login", json={
            "email": "reader@example.com", "password": "ReaderPass1!"
        })
        other_headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
        resp = client.get(f"/api/tasks/{test_task.id}", headers=other_headers)
        assert resp.status_code == 403


class TestUpdateTask:
    def test_update_task_title_and_status(self, client, auth_headers, test_task):
        resp = client.put(
            f"/api/tasks/{test_task.id}",
            json={"title": "Updated Title", "status": "DONE"},
            headers=auth_headers,
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["title"] == "Updated Title"
        assert data["status"] == "DONE"

    def test_update_task_invalid_status_returns_422(self, client, auth_headers, test_task):
        resp = client.put(
            f"/api/tasks/{test_task.id}",
            json={"status": "INVALID_STATUS"},
            headers=auth_headers,
        )
        assert resp.status_code == 422

    def test_update_task_not_found(self, client, auth_headers):
        resp = client.put(
            "/api/tasks/99999",
            json={"title": "Ghost Task"},
            headers=auth_headers,
        )
        assert resp.status_code == 404


class TestDeleteTask:
    def test_delete_task_success(self, client, auth_headers, test_task):
        resp = client.delete(f"/api/tasks/{test_task.id}", headers=auth_headers)
        assert resp.status_code == 204
        # Verify it's gone
        get_resp = client.get(f"/api/tasks/{test_task.id}", headers=auth_headers)
        assert get_resp.status_code == 404

    def test_delete_task_not_found(self, client, auth_headers):
        resp = client.delete("/api/tasks/99999", headers=auth_headers)
        assert resp.status_code == 404

    def test_delete_task_cross_user_forbidden(self, client, auth_headers, test_task):
        client.post("/api/auth/register", json={
            "email": "deleter@example.com", "password": "DeleterPass1!"
        })
        login = client.post("/api/auth/login", json={
            "email": "deleter@example.com", "password": "DeleterPass1!"
        })
        other_headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
        resp = client.delete(f"/api/tasks/{test_task.id}", headers=other_headers)
        assert resp.status_code == 403
