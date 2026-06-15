"""
Integration tests for /api/projects/* endpoints — full HTTP cycle.
"""
import pytest


class TestCreateProject:
    def test_create_project_success(self, client, auth_headers):
        resp = client.post(
            "/api/projects",
            json={"name": "Alpha Project", "description": "First project"},
            headers=auth_headers,
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["name"] == "Alpha Project"
        assert data["description"] == "First project"
        assert "id" in data
        assert "owner_id" in data

    def test_create_project_unauthenticated_returns_403(self, client):
        resp = client.post(
            "/api/projects", json={"name": "Unauth Project"}
        )
        assert resp.status_code in (401, 403)

    def test_create_project_missing_name_returns_422(self, client, auth_headers):
        resp = client.post(
            "/api/projects", json={"description": "No name"},
            headers=auth_headers
        )
        assert resp.status_code == 422


class TestListProjects:
    def test_list_projects_returns_owned(self, client, auth_headers, test_project):
        resp = client.get("/api/projects", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] >= 1
        ids = [p["id"] for p in data["items"]]
        assert test_project.id in ids

    def test_list_projects_pagination(self, client, auth_headers):
        # Create 5 projects
        for i in range(5):
            client.post("/api/projects", json={"name": f"Project {i}"}, headers=auth_headers)
        resp = client.get("/api/projects?skip=0&limit=2", headers=auth_headers)
        assert resp.status_code == 200
        assert len(resp.json()["items"]) == 2

    def test_list_projects_unauthenticated(self, client):
        resp = client.get("/api/projects")
        assert resp.status_code in (401, 403)


class TestGetProject:
    def test_get_project_by_owner(self, client, auth_headers, test_project):
        resp = client.get(f"/api/projects/{test_project.id}", headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["id"] == test_project.id

    def test_get_project_not_found(self, client, auth_headers):
        resp = client.get("/api/projects/99999", headers=auth_headers)
        assert resp.status_code == 404

    def test_get_project_cross_user_forbidden(self, client, auth_headers, test_project):
        # Register and login another user
        client.post("/api/auth/register", json={
            "email": "other@example.com", "password": "OtherPass1!"
        })
        login_resp = client.post("/api/auth/login", json={
            "email": "other@example.com", "password": "OtherPass1!"
        })
        other_token = login_resp.json()["access_token"]
        other_headers = {"Authorization": f"Bearer {other_token}"}

        resp = client.get(f"/api/projects/{test_project.id}", headers=other_headers)
        assert resp.status_code == 403


class TestUpdateProject:
    def test_update_project_name(self, client, auth_headers, test_project):
        resp = client.put(
            f"/api/projects/{test_project.id}",
            json={"name": "Renamed Project"},
            headers=auth_headers,
        )
        assert resp.status_code == 200
        assert resp.json()["name"] == "Renamed Project"

    def test_update_project_not_found(self, client, auth_headers):
        resp = client.put(
            "/api/projects/99999",
            json={"name": "Ghost"},
            headers=auth_headers,
        )
        assert resp.status_code == 404


class TestDeleteProject:
    def test_delete_project_success(self, client, auth_headers, test_project):
        resp = client.delete(
            f"/api/projects/{test_project.id}", headers=auth_headers
        )
        assert resp.status_code == 204
        # Verify it's gone
        get_resp = client.get(
            f"/api/projects/{test_project.id}", headers=auth_headers
        )
        assert get_resp.status_code == 404

    def test_delete_project_not_found(self, client, auth_headers):
        resp = client.delete("/api/projects/99999", headers=auth_headers)
        assert resp.status_code == 404

    def test_delete_project_cross_user_forbidden(self, client, auth_headers, test_project):
        client.post("/api/auth/register", json={
            "email": "attacker@example.com", "password": "AttackPass1!"
        })
        login_resp = client.post("/api/auth/login", json={
            "email": "attacker@example.com", "password": "AttackPass1!"
        })
        attacker_token = login_resp.json()["access_token"]
        attacker_headers = {"Authorization": f"Bearer {attacker_token}"}

        resp = client.delete(
            f"/api/projects/{test_project.id}", headers=attacker_headers
        )
        assert resp.status_code == 403
