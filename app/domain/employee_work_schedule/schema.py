from datetime import date, datetime, time
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator


class EmployeeWorkScheduleCreateRequest(BaseModel):
    """Payload for assigning a work schedule to an employee."""

    employee_id: UUID
    work_schedule_id: UUID
    effective_from: date
    effective_to: date | None = None
    notes: str | None = Field(default=None, max_length=255)
    is_active: bool = True

    @model_validator(mode="after")
    def validate_dates(self) -> "EmployeeWorkScheduleCreateRequest":
        if self.effective_to is not None and self.effective_to < self.effective_from:
            raise ValueError("effective_to must be on or after effective_from.")
        return self


class EmployeeWorkScheduleUpdateRequest(BaseModel):
    """Partial update payload for an employee work schedule assignment."""

    work_schedule_id: UUID | None = None
    effective_from: date | None = None
    effective_to: date | None = None
    notes: str | None = Field(default=None, max_length=255)
    is_active: bool | None = None

    @model_validator(mode="after")
    def validate_dates(self) -> "EmployeeWorkScheduleUpdateRequest":
        if (
            self.effective_from is not None
            and self.effective_to is not None
            and self.effective_to < self.effective_from
        ):
            raise ValueError("effective_to must be on or after effective_from.")
        return self


class WorkScheduleSummary(BaseModel):
    """Embedded work schedule summary in assignment responses."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    code: str
    name: str
    start_time: time
    end_time: time
    working_days: list[str]


class EmployeeWorkScheduleResponse(BaseModel):
    """Public representation of an employee work schedule assignment."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    employee_id: UUID
    work_schedule_id: UUID
    effective_from: date
    effective_to: date | None
    notes: str | None
    is_active: bool
    create_by: UUID | None = None
    company_code: str | None = None
    created_at: datetime
    updated_at: datetime
    work_schedule: WorkScheduleSummary | None = None
