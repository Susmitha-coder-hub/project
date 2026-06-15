from fastapi import HTTPException, status


class AppException(Exception):
    """Base application exception."""

    def __init__(self, message: str, status_code: int = 400):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class NotFoundException(AppException):
    def __init__(self, resource: str = "Resource"):
        super().__init__(
            message=f"{resource} not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )


class ForbiddenException(AppException):
    def __init__(self, message: str = "You do not have permission to access this resource."):
        super().__init__(message=message, status_code=status.HTTP_403_FORBIDDEN)


class ConflictException(AppException):
    def __init__(self, message: str = "Resource already exists."):
        super().__init__(message=message, status_code=status.HTTP_409_CONFLICT)


class UnauthorizedException(AppException):
    def __init__(self, message: str = "Authentication required."):
        super().__init__(message=message, status_code=status.HTTP_401_UNAUTHORIZED)


class ValidationException(AppException):
    def __init__(self, message: str = "Validation error."):
        super().__init__(message=message, status_code=status.HTTP_422_UNPROCESSABLE_ENTITY)


def raise_not_found(resource: str = "Resource") -> None:
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"{resource} not found.",
    )


def raise_forbidden(message: str = "You do not have permission to perform this action.") -> None:
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail=message,
    )


def raise_conflict(message: str = "Resource already exists.") -> None:
    raise HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail=message,
    )
