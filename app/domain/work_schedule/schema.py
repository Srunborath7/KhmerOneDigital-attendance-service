from datetime import datetime, time
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

Weekday = Literal["mon", "tue", "wed", "thu", "fri", "sat", "sun"]


class WorkScheduleCreateRequest(BaseModel):
    """Payload for creating a work schedule (code is auto-generated)."""

    name: str = Field(min_length=2, max_length=100)
    description: str | None = Field(default=None, max_length=255)

    start_time: time
    end_time: time
    break_start_time: time | None = None
    break_end_time: time | None = None
    break_minutes: int = Field(default=60, ge=0, le=480)

    grace_late_minutes: int = Field(default=15, ge=0, le=240)
    early_leave_minutes: int = Field(default=0, ge=0, le=240)

    working_days: list[Weekday] = Field(
        default_factory=lambda: ["mon", "tue", "wed", "thu", "fri"],
        min_length=1,
    )
    timezone: str = Field(default="Asia/Phnom_Penh", min_length=2, max_length=64)
    is_default: bool = False
    is_flexible: bool = False
    is_active: bool = True

    @model_validator(mode="after")
    def validate_times(self) -> "WorkScheduleCreateRequest":
        if (self.break_start_time is None) != (self.break_end_time is None):
            raise ValueError("Both break_start_time and break_end_time must be provided together.")
        if (
            self.break_start_time is not None
            and self.break_end_time is not None
            and self.break_end_time <= self.break_start_time
        ):
            raise ValueError("break_end_time must be after break_start_time.")
        return self


class WorkScheduleUpdateRequest(BaseModel):
    """Partial update payload for a work schedule."""

    name: str | None = Field(default=None, min_length=2, max_length=100)
    description: str | None = Field(default=None, max_length=255)

    start_time: time | None = None
    end_time: time | None = None
    break_start_time: time | None = None
    break_end_time: time | None = None
    break_minutes: int | None = Field(default=None, ge=0, le=480)

    grace_late_minutes: int | None = Field(default=None, ge=0, le=240)
    early_leave_minutes: int | None = Field(default=None, ge=0, le=240)

    working_days: list[Weekday] | None = Field(default=None, min_length=1)
    timezone: str | None = Field(default=None, min_length=2, max_length=64)
    is_default: bool | None = None
    is_flexible: bool | None = None
    is_active: bool | None = None

    @model_validator(mode="after")
    def validate_break_times(self) -> "WorkScheduleUpdateRequest":
        if (
            self.break_start_time is not None
            and self.break_end_time is not None
            and self.break_end_time <= self.break_start_time
        ):
            raise ValueError("break_end_time must be after break_start_time.")
        return self


class WorkScheduleResponse(BaseModel):
    """Public representation of a work schedule."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    code: str
    name: str
    description: str | None
    start_time: time
    end_time: time
    break_start_time: time | None
    break_end_time: time | None
    break_minutes: int
    grace_late_minutes: int
    early_leave_minutes: int
    working_days: list[Weekday]
    timezone: str
    is_default: bool
    is_flexible: bool
    is_active: bool
    create_by: UUID | None = None
    company_code: str | None = None
    created_at: datetime
    updated_at: datetime
