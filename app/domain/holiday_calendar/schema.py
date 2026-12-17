from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.core.enum import HolidayType


class HolidayCalendarCreateRequest(BaseModel):
    """Payload for creating a holiday calendar entry."""

    name: str = Field(min_length=2, max_length=120)
    holiday_date: date
    holiday_type: HolidayType = HolidayType.PUBLIC
    is_paid: bool = True
    is_recurring: bool = False
    branch_id: UUID | None = None
    description: str | None = Field(default=None, max_length=255)
    is_active: bool = True


class HolidayCalendarUpdateRequest(BaseModel):
    """Partial update payload for a holiday calendar entry."""

    name: str | None = Field(default=None, min_length=2, max_length=120)
    holiday_date: date | None = None
    holiday_type: HolidayType | None = None
    is_paid: bool | None = None
    is_recurring: bool | None = None
    branch_id: UUID | None = None
    description: str | None = Field(default=None, max_length=255)
    is_active: bool | None = None


class HolidayCalendarResponse(BaseModel):
    """Public representation of a holiday calendar entry."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    holiday_date: date
    holiday_type: HolidayType
    is_paid: bool
    is_recurring: bool
    branch_id: UUID | None
    description: str | None
    is_active: bool
    create_by: UUID | None = None
    company_code: str | None = None
    created_at: datetime
    updated_at: datetime


class HolidayPresetItem(BaseModel):
    """Preset Cambodia holiday entry returned by the Khmer presets endpoint."""

    name: str
    holiday_date: date
    holiday_type: HolidayType = HolidayType.PUBLIC
    is_paid: bool = True
    is_recurring: bool = False
