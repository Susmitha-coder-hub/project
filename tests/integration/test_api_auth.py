"""
Integration tests for /api/auth/* endpoints — tests the full HTTP request/response cycle.
"""
import pytest


class TestRegisterEndpoint:
    def test_register_success_returns_201(self, client):
        resp = client.post("/api/auth/register", json={
            "email": "newuser@example.com",
            "password": "ValidPass123!"
        })
        assert resp.status_code == 201
        data = resp.json()
        assert data["email"] == "newuser@example.com"
        assert data["is_active"] is True
        assert "id" in data
        assert "hashed_password" not in data

    def test_register_duplicate_email_returns_409(self, client, test_user):
        resp = client.post("/api/auth/register", json={
            "email": test_user.email,
            "password": "AnotherPass1!"
        })
        assert resp.status_code == 409

    def test_register_invalid_email_returns_422(self, client):
        resp = client.post("/api/auth/register", json={
            "email": "not-an-email",
            "password": "ValidPass123!"
        })
        assert resp.status_code == 422

    def test_register_short_password_returns_422(self, client):
        resp = client.post("/api/auth/register", json={
            "email": "user@example.com",
            "password": "short"
        })
        assert resp.status_code == 422

    def test_register_missing_fields_returns_422(self, client):
        resp = client.post("/api/auth/register", json={"email": "x@example.com"})
        assert resp.status_code == 422


class TestLoginEndpoint:
    def test_login_success_returns_token(self, client, test_user, test_user_data):
        resp = client.post("/api/auth/login", json=test_user_data)
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    def test_login_wrong_password_returns_401(self, client, test_user):
        resp = client.post("/api/auth/login", json={
            "email": test_user.email,
            "password": "WrongPassword!"
        })
        assert resp.status_code == 401

    def test_login_unknown_user_returns_401(self, client):
        resp = client.post("/api/auth/login", json={
            "email": "ghost@example.com",
            "password": "SomePass1!"
        })
        assert resp.status_code == 401

    def test_login_invalid_email_format_returns_422(self, client):
        resp = client.post("/api/auth/login", json={
            "email": "bad-email",
            "password": "SomePass1!"
        })
        assert resp.status_code == 422


class TestGetMeEndpoint:
    def test_get_me_authenticated_returns_user(self, client, auth_headers, test_user):
        resp = client.get("/api/users/me", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["email"] == test_user.email
        assert data["id"] == test_user.id

    def test_get_me_unauthenticated_returns_403(self, client):
        resp = client.get("/api/users/me")
        assert resp.status_code in (401, 403)

    def test_get_me_invalid_token_returns_401(self, client):
        resp = client.get(
            "/api/users/me", headers={"Authorization": "Bearer invalid.jwt.token"}
        )
        assert resp.status_code == 401
