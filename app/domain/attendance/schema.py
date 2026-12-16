from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.core.enum import AttendanceStatus, CheckInSource
from app.domain.employee_work_schedule.schema import WorkScheduleSummary


class AttendanceCheckInRequest(BaseModel):
    """Payload for employee check-in."""

    employee_id: UUID
    attendance_date: date | None = None
    check_in_at: datetime | None = None
    source: CheckInSource = CheckInSource.WEB
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    note: str | None = Field(default=None, max_length=255)


class AttendanceCheckOutRequest(BaseModel):
    """Payload for employee check-out."""

    employee_id: UUID
    attendance_date: date | None = None
    check_out_at: datetime | None = None
    source: CheckInSource = CheckInSource.WEB
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    note: str | None = Field(default=None, max_length=255)


class MyAttendanceCheckInRequest(BaseModel):
    """Self-service payload for the authenticated user's check-in."""

    attendance_date: date | None = None
    check_in_at: datetime | None = None
    source: CheckInSource = CheckInSource.WEB
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    note: str | None = Field(default=None, max_length=255)


class MyAttendanceCheckOutRequest(BaseModel):
    """Self-service payload for the authenticated user's check-out."""

    attendance_date: date | None = None
    check_out_at: datetime | None = None
    source: CheckInSource = CheckInSource.WEB
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    note: str | None = Field(default=None, max_length=255)


class AttendanceCreateRequest(BaseModel):
    """Admin/manual payload for creating an attendance record."""

    employee_id: UUID
    work_schedule_id: UUID | None = None
    attendance_date: date
    check_in_at: datetime | None = None
    check_out_at: datetime | None = None
    check_in_source: CheckInSource = CheckInSource.MANUAL
    check_out_source: CheckInSource | None = None
    check_in_note: str | None = Field(default=None, max_length=255)
    check_out_note: str | None = Field(default=None, max_length=255)
    status: AttendanceStatus = AttendanceStatus.PRESENT
    late_minutes: int = Field(default=0, ge=0)
    early_leave_minutes: int = Field(default=0, ge=0)
    worked_minutes: int = Field(default=0, ge=0)
    overtime_minutes: int = Field(default=0, ge=0)

    @model_validator(mode="after")
    def validate_times(self) -> "AttendanceCreateRequest":
        if (
            self.check_in_at is not None
            and self.check_out_at is not None
            and self.check_out_at < self.check_in_at
        ):
            raise ValueError("check_out_at must be on or after check_in_at.")
        return self


class AttendanceUpdateRequest(BaseModel):
    """Partial update payload for an attendance record."""

    work_schedule_id: UUID | None = None
    check_in_at: datetime | None = None
    check_out_at: datetime | None = None
    check_in_source: CheckInSource | None = None
    check_out_source: CheckInSource | None = None
    check_in_note: str | None = Field(default=None, max_length=255)
    check_out_note: str | None = Field(default=None, max_length=255)
    status: AttendanceStatus | None = None
    late_minutes: int | None = Field(default=None, ge=0)
    early_leave_minutes: int | None = Field(default=None, ge=0)
    worked_minutes: int | None = Field(default=None, ge=0)
    overtime_minutes: int | None = Field(default=None, ge=0)
    is_active: bool | None = None

    @model_validator(mode="after")
    def validate_times(self) -> "AttendanceUpdateRequest":
        if (
            self.check_in_at is not None
            and self.check_out_at is not None
            and self.check_out_at < self.check_in_at
        ):
            raise ValueError("check_out_at must be on or after check_in_at.")
        return self


class AttendanceResponse(BaseModel):
    """Public representation of a daily attendance record."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    employee_id: UUID
    work_schedule_id: UUID | None
    attendance_date: date
    check_in_at: datetime | None
    check_out_at: datetime | None
    check_in_source: CheckInSource
    check_out_source: CheckInSource | None
    check_in_latitude: float | None
    check_in_longitude: float | None
    check_out_latitude: float | None
    check_out_longitude: float | None
    check_in_note: str | None
    check_out_note: str | None
    status: AttendanceStatus
    late_minutes: int
    early_leave_minutes: int
    worked_minutes: int
    overtime_minutes: int
    is_active: bool
    create_by: UUID | None = None
    company_code: str | None = None
    created_at: datetime
    updated_at: datetime
    work_schedule: WorkScheduleSummary | None = None
