from datetime import date, datetime, time
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

OvertimeType = Literal["weekday", "weekend", "holiday"]
OvertimeStatus = Literal["pending", "approved", "rejected", "cancelled"]


class OvertimeRequestCreateRequest(BaseModel):
    """Payload for submitting an overtime request."""

    employee_id: UUID
    overtime_date: date
    start_time: time
    end_time: time
    total_hours: float | None = Field(default=None, gt=0, le=24, examples=[2.5])
    overtime_type: OvertimeType = "weekday"
    multiplier: float | None = Field(default=None, ge=1, le=5, examples=[1.5])
    reason: str | None = Field(default=None, max_length=500)
    branch_id: UUID | None = None
    department_id: UUID | None = None

    @model_validator(mode="after")
    def validate_times(self) -> "OvertimeRequestCreateRequest":
        if self.end_time <= self.start_time:
            raise ValueError("end_time must be after start_time.")
        return self


class OvertimeRequestUpdateRequest(BaseModel):
    """Partial update payload for a pending overtime request."""

    overtime_date: date | None = None
    start_time: time | None = None
    end_time: time | None = None
    total_hours: float | None = Field(default=None, gt=0, le=24, examples=[2.5])
    overtime_type: OvertimeType | None = None
    multiplier: float | None = Field(default=None, ge=1, le=5, examples=[1.5])
    reason: str | None = Field(default=None, max_length=500)

    @model_validator(mode="after")
    def validate_times(self) -> "OvertimeRequestUpdateRequest":
        if (
            self.start_time is not None
            and self.end_time is not None
            and self.end_time <= self.start_time
        ):
            raise ValueError("end_time must be after start_time.")
        return self


class OvertimeRequestReviewRequest(BaseModel):
    """Payload for approving or rejecting an overtime request."""

    status: Literal["approved", "rejected"]
    review_note: str | None = Field(default=None, max_length=500)


class OvertimeRequestResponse(BaseModel):
    """Public representation of an overtime request."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    employee_id: UUID
    overtime_date: date
    start_time: time
    end_time: time
    total_hours: float = Field(examples=[2.5])
    overtime_type: OvertimeType
    multiplier: float = Field(examples=[1.5])
    reason: str | None = None
    status: OvertimeStatus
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
