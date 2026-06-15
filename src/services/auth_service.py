from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from src.database.repository import UserRepository
from src.core.security import hash_password, verify_password, create_access_token
from src.database.models import User


class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.user_repo = UserRepository(db)

    def register(self, email: str, password: str) -> User:
        """Register a new user. Raises 409 if email already in use."""
        if self.user_repo.email_exists(email):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"An account with email '{email}' already exists.",
            )
        hashed = hash_password(password)
        return self.user_repo.create_user(email=email, hashed_password=hashed)

    def login(self, email: str, password: str) -> str:
        """Authenticate user and return a JWT access token. Raises 401 on failure."""
        user = self.user_repo.get_user_by_email(email)
        if not user or not verify_password(password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password.",
                headers={"WWW-Authenticate": "Bearer"},
            )
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account is disabled. Contact support.",
            )
        return create_access_token(subject=user.email)
