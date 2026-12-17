from typing import Any, Generic, TypeVar

from pydantic import BaseModel

from app.core.lib.translate import translate_message

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    """Standard API response envelope."""

    success: bool = True
    message: str = "Success"
    data: T | None = None


class PaginatedResponse(BaseModel, Generic[T]):
    """Standard paginated API response envelope."""

    success: bool = True
    message: str = "Success"
    data: list[T]
    total: int
    skip: int = 0
    limit: int = 100


class ErrorResponse(BaseModel):
    """Standard error response envelope."""

    success: bool = False
    message: str
    detail: Any = None


def success_response(data: T | None = None, message: str = "Success") -> ApiResponse[T]:
    """Build a standard success response."""
    return ApiResponse(success=True, message=translate_message(message), data=data)


def paginated_response(
    data: list[T],
    total: int,
    skip: int = 0,
    limit: int = 100,
    message: str = "Success",
) -> PaginatedResponse[T]:
    """Build a standard paginated response."""
    return PaginatedResponse(
        success=True,
        message=translate_message(message),
        data=data,
        total=total,
        skip=skip,
        limit=limit,
    )
