from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator


class EventTypeCreateRequest(BaseModel):
    """Payload for creating an event type."""

    name: str = Field(min_length=2, max_length=100)
    description: str | None = Field(default=None, max_length=255)
    is_active: bool = True


class EventTypeUpdateRequest(BaseModel):
    """Partial update payload for an event type."""

    name: str | None = Field(default=None, min_length=2, max_length=100)
    description: str | None = Field(default=None, max_length=255)
    is_active: bool | None = None


class EventTypeResponse(BaseModel):
    """Public representation of an event type."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: str | None
    is_active: bool
    create_by: UUID | None = None
    company_code: str | None = None
    created_at: datetime
    updated_at: datetime


class EventTypeSummary(BaseModel):
    """Embedded event type summary in event responses."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str


class EventCreateRequest(BaseModel):
    """Payload for creating a calendar event."""

    title: str = Field(min_length=2, max_length=150)
    event_type_id: UUID | None = None
    description: str | None = Field(default=None, max_length=500)
    location: str | None = Field(default=None, max_length=200)
    start_at: datetime
    end_at: datetime
    is_all_day: bool = False
    color: str | None = Field(default="#2563EB", max_length=20)
    branch_id: UUID | None = None
    department_id: UUID | None = None
    is_active: bool = True

    @model_validator(mode="after")
    def validate_range(self) -> "EventCreateRequest":
        if self.end_at < self.start_at:
            raise ValueError("end_at must be on or after start_at.")
        return self


class EventUpdateRequest(BaseModel):
    """Partial update payload for a calendar event."""

    title: str | None = Field(default=None, min_length=2, max_length=150)
    event_type_id: UUID | None = None
    description: str | None = Field(default=None, max_length=500)
    location: str | None = Field(default=None, max_length=200)
    start_at: datetime | None = None
    end_at: datetime | None = None
    is_all_day: bool | None = None
    color: str | None = Field(default=None, max_length=20)
    branch_id: UUID | None = None
    department_id: UUID | None = None
    is_active: bool | None = None

    @model_validator(mode="after")
    def validate_range(self) -> "EventUpdateRequest":
        if (
            self.start_at is not None
            and self.end_at is not None
            and self.end_at < self.start_at
        ):
            raise ValueError("end_at must be on or after start_at.")
        return self


class EventResponse(BaseModel):
    """Public representation of a calendar event."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    event_type_id: UUID | None
    description: str | None
    location: str | None
    start_at: datetime
    end_at: datetime
    is_all_day: bool
    color: str | None
    branch_id: UUID | None
    department_id: UUID | None
    is_active: bool
    create_by: UUID | None = None
    company_code: str | None = None
    created_at: datetime
    updated_at: datetime
    event_type: EventTypeSummary | None = None
