from datetime import date, datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

LeaveStatus = Literal["pending", "approved", "rejected", "cancelled"]
HalfDayPeriod = Literal["morning", "afternoon"]


class LeaveTypeCreateRequest(BaseModel):
    """Payload for creating a leave type."""

    name: str = Field(min_length=2, max_length=100)
    description: str | None = Field(default=None, max_length=255)
    default_days_per_year: float = Field(default=0.0, ge=0, le=366, examples=[18])
    is_paid: bool = True
    requires_attachment: bool = False
    is_active: bool = True


class LeaveTypeUpdateRequest(BaseModel):
    """Partial update payload for a leave type."""

    name: str | None = Field(default=None, min_length=2, max_length=100)
    description: str | None = Field(default=None, max_length=255)
    default_days_per_year: float | None = Field(default=None, ge=0, le=366, examples=[18])
    is_paid: bool | None = None
    requires_attachment: bool | None = None
    is_active: bool | None = None


class LeaveTypeResponse(BaseModel):
    """Public representation of a leave type."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: str | None
    default_days_per_year: float = Field(examples=[18])
    is_paid: bool
    requires_attachment: bool
    is_active: bool
    create_by: UUID | None = None
    company_code: str | None = None
    created_at: datetime
    updated_at: datetime


class LeaveTypeSummary(BaseModel):
    """Embedded leave type summary in leave request responses."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    is_paid: bool


class LeaveRequestCreateRequest(BaseModel):
    """Payload for submitting a leave request."""

    employee_id: UUID
    leave_type_id: UUID
    start_date: date
    end_date: date
    total_days: float | None = Field(default=None, gt=0, le=366, examples=[1])
    is_half_day: bool = False
    half_day_period: HalfDayPeriod | None = None
    reason: str | None = Field(default=None, max_length=500)
    attachment_url: str | None = Field(default=None, max_length=500)
    branch_id: UUID | None = None
    department_id: UUID | None = None

    @model_validator(mode="after")
    def validate_dates(self) -> "LeaveRequestCreateRequest":
        if self.end_date < self.start_date:
            raise ValueError("end_date must be on or after start_date.")
        if self.is_half_day:
            if self.end_date != self.start_date:
                raise ValueError("Half-day leave must have start_date equal to end_date.")
            if self.half_day_period is None:
                raise ValueError("half_day_period is required for half-day leave.")
        elif self.half_day_period is not None:
            raise ValueError("half_day_period can only be set when is_half_day is True.")
        return self


class LeaveRequestUpdateRequest(BaseModel):
    """Partial update payload for a pending leave request."""

    leave_type_id: UUID | None = None
    start_date: date | None = None
    end_date: date | None = None
    total_days: float | None = Field(default=None, gt=0, le=366, examples=[1])
    is_half_day: bool | None = None
    half_day_period: HalfDayPeriod | None = None
    reason: str | None = Field(default=None, max_length=500)
    attachment_url: str | None = Field(default=None, max_length=500)

    @model_validator(mode="after")
    def validate_dates(self) -> "LeaveRequestUpdateRequest":
        if (
            self.start_date is not None
            and self.end_date is not None
            and self.end_date < self.start_date
        ):
            raise ValueError("end_date must be on or after start_date.")
        return self


class LeaveRequestReviewRequest(BaseModel):
    """Payload for approving or rejecting a leave request."""

    status: Literal["approved", "rejected"]
    review_note: str | None = Field(default=None, max_length=500)


class LeaveRequestResponse(BaseModel):
    """Public representation of a leave request."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    employee_id: UUID
    leave_type_id: UUID
    leave_type: LeaveTypeSummary | None = None
    start_date: date
    end_date: date
    total_days: float = Field(examples=[1])
    is_half_day: bool
    half_day_period: str | None = None
    reason: str | None = None
    attachment_url: str | None = None
    status: LeaveStatus
    reviewed_by: UUID | None = None
    reviewed_at: datetime | None = None
    review_note: str | None = None
    branch_id: UUID | None = None
    department_id: UUID | None = None
    is_active: bool
    create_by: UUID | None = None
    company_code: str | None = None
    created_at: datetime
    updated_at: datetime
