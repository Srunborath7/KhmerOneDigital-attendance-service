from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class CheckInLocationCreateRequest(BaseModel):
    """Payload for creating a check-in geofence location."""

    name: str = Field(min_length=2, max_length=120, examples=["Head Office - Phnom Penh"])
    address: str | None = Field(default=None, max_length=255)
    latitude: float = Field(ge=-90, le=90, examples=[11.5564])
    longitude: float = Field(ge=-180, le=180, examples=[104.9282])
    radius_meters: int = Field(default=100, ge=10, le=50000, examples=[100])
    branch_id: UUID | None = None
    department_id: UUID | None = None
    is_default: bool = False
    description: str | None = Field(default=None, max_length=255)
    is_active: bool = True


class CheckInLocationUpdateRequest(BaseModel):
    """Partial update payload for a check-in geofence location."""

    name: str | None = Field(default=None, min_length=2, max_length=120)
    address: str | None = Field(default=None, max_length=255)
    latitude: float | None = Field(default=None, ge=-90, le=90, examples=[11.5564])
    longitude: float | None = Field(default=None, ge=-180, le=180, examples=[104.9282])
    radius_meters: int | None = Field(default=None, ge=10, le=50000, examples=[100])
    branch_id: UUID | None = None
    department_id: UUID | None = None
    is_default: bool | None = None
    description: str | None = Field(default=None, max_length=255)
    is_active: bool | None = None


class CheckInLocationResponse(BaseModel):
    """Public representation of a check-in geofence location."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    address: str | None
    latitude: float = Field(examples=[11.5564])
    longitude: float = Field(examples=[104.9282])
    radius_meters: int = Field(examples=[100])
    branch_id: UUID | None = None
    department_id: UUID | None = None
    is_default: bool
    description: str | None = None
    is_active: bool
    create_by: UUID | None = None
    company_code: str | None = None
    created_at: datetime
    updated_at: datetime
