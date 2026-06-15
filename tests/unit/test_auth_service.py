"""
Unit tests for AuthService — tests business logic in isolation using
an in-memory SQLite DB (fixtures from conftest.py).
"""
import pytest
from fastapi import HTTPException

from src.services.auth_service import AuthService
from src.core.security import verify_password, create_access_token, decode_access_token
from src.database.repository import UserRepository


class TestAuthServiceRegister:
    def test_register_new_user_success(self, db_session):
        service = AuthService(db_session)
        user = service.register(email="new@example.com", password="ValidPass1!")
        assert user.id is not None
        assert user.email == "new@example.com"
        assert user.is_active is True
        # Password should be stored hashed, not plaintext
        assert user.hashed_password != "ValidPass1!"
        assert verify_password("ValidPass1!", user.hashed_password)

    def test_register_duplicate_email_raises_409(self, db_session, test_user):
        service = AuthService(db_session)
        with pytest.raises(HTTPException) as exc_info:
            service.register(email=test_user.email, password="AnotherPass1!")
        assert exc_info.value.status_code == 409
        assert "already exists" in exc_info.value.detail

    def test_register_persists_user_to_db(self, db_session):
        service = AuthService(db_session)
        service.register(email="persist@example.com", password="ValidPass1!")
        repo = UserRepository(db_session)
        found = repo.get_user_by_email("persist@example.com")
        assert found is not None
        assert found.email == "persist@example.com"


class TestAuthServiceLogin:
    def test_login_success_returns_jwt(self, db_session, test_user, test_user_data):
        service = AuthService(db_session)
        token = service.login(
            email=test_user_data["email"], password=test_user_data["password"]
        )
        assert isinstance(token, str)
        # Decode token and check subject
        subject = decode_access_token(token)
        assert subject == test_user.email

    def test_login_wrong_password_raises_401(self, db_session, test_user):
        service = AuthService(db_session)
        with pytest.raises(HTTPException) as exc_info:
            service.login(email=test_user.email, password="WrongPassword!")
        assert exc_info.value.status_code == 401

    def test_login_nonexistent_user_raises_401(self, db_session):
        service = AuthService(db_session)
        with pytest.raises(HTTPException) as exc_info:
            service.login(email="ghost@example.com", password="SomePass1!")
        assert exc_info.value.status_code == 401

    def test_login_inactive_user_raises_403(self, db_session, test_user):
        # Mark user inactive
        test_user.is_active = False
        db_session.commit()

        service = AuthService(db_session)
        with pytest.raises(HTTPException) as exc_info:
            service.login(email=test_user.email, password="SecurePass123!")
        assert exc_info.value.status_code == 403


class TestJWTUtils:
    def test_create_and_decode_token(self):
        token = create_access_token(subject="user@example.com")
        decoded = decode_access_token(token)
        assert decoded == "user@example.com"

    def test_decode_invalid_token_returns_none(self):
        result = decode_access_token("invalid.jwt.token")
        assert result is None

    def test_decode_tampered_token_returns_none(self):
        token = create_access_token(subject="user@example.com")
        tampered = token[:-5] + "XXXXX"
        result = decode_access_token(tampered)
        assert result is None
