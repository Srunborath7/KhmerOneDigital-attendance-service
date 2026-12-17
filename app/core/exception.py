from typing import Any

from fastapi import HTTPException, status

from app.core.lib.translate import translate_message


class AppException(HTTPException):
    """Base application HTTP exception."""

    def __init__(
        self,
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail: Any = "An unexpected error occurred.",
        headers: dict[str, str] | None = None,
    ) -> None:
        translated_detail = translate_message(detail) if isinstance(detail, str) else detail
        super().__init__(status_code=status_code, detail=translated_detail, headers=headers)


class BadRequestException(AppException):
    """400 Bad Request exception."""

    def __init__(self, detail: Any = "Bad request.") -> None:
        super().__init__(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)


class UnauthorizedException(AppException):
    """401 Unauthorized exception."""

    def __init__(self, detail: Any = "Unauthorized.") -> None:
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            headers={"WWW-Authenticate": "Bearer"},
        )


class ForbiddenException(AppException):
    """403 Forbidden exception."""

    def __init__(self, detail: Any = "Forbidden.") -> None:
        super().__init__(status_code=status.HTTP_403_FORBIDDEN, detail=detail)


class NotFoundException(AppException):
    """404 Not Found exception."""

    def __init__(self, detail: Any = "Resource not found.") -> None:
        super().__init__(status_code=status.HTTP_404_NOT_FOUND, detail=detail)


class ConflictException(AppException):
    """409 Conflict exception."""

    def __init__(self, detail: Any = "Resource already exists.") -> None:
        super().__init__(status_code=status.HTTP_409_CONFLICT, detail=detail)
