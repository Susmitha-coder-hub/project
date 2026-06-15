from fastapi import APIRouter, Depends

from src.core.security import get_current_user
from src.database.models import User
from src.schemas.auth import UserResponse

router = APIRouter(prefix="/api/users", tags=["Users"])


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current authenticated user",
    description="Returns the profile of the currently authenticated user based on JWT token.",
)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user
