from datetime import datetime, time
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator


class AttendanceSettingCreateRequest(BaseModel):
    """Payload for creating company or branch attendance settings."""

    branch_id: UUID | None = None
    require_gps: bool = False
    enforce_geofence: bool = False
    allow_remote_check_in: bool = True
    allow_mobile_check_in: bool = True
    allow_web_check_in: bool = True
    default_work_schedule_id: UUID | None = None
    default_grace_minutes: int = Field(default=15, ge=0, le=240, examples=[15])
    auto_check_out_enabled: bool = False
    auto_check_out_time: time | None = None
    is_active: bool = True

    @model_validator(mode="after")
    def validate_policies(self) -> "AttendanceSettingCreateRequest":
        if self.auto_check_out_enabled and self.auto_check_out_time is None:
            raise ValueError(
                "auto_check_out_time is required when auto_check_out_enabled is True."
            )
        if self.enforce_geofence and not self.require_gps:
            raise ValueError(
                "require_gps must be True when enforce_geofence is enabled."
            )
        return self


class AttendanceSettingUpdateRequest(BaseModel):
    """Partial update payload for attendance settings."""

    branch_id: UUID | None = None
    require_gps: bool | None = None
    enforce_geofence: bool | None = None
    allow_remote_check_in: bool | None = None
    allow_mobile_check_in: bool | None = None
    allow_web_check_in: bool | None = None
    default_work_schedule_id: UUID | None = None
    default_grace_minutes: int | None = Field(default=None, ge=0, le=240, examples=[15])
    auto_check_out_enabled: bool | None = None
    auto_check_out_time: time | None = None
    is_active: bool | None = None


class AttendanceSettingResponse(BaseModel):
    """Public representation of attendance settings."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    branch_id: UUID | None = None
    require_gps: bool
    enforce_geofence: bool
    allow_remote_check_in: bool
    allow_mobile_check_in: bool
    allow_web_check_in: bool
    default_work_schedule_id: UUID | None = None
    default_grace_minutes: int = Field(examples=[15])
    auto_check_out_enabled: bool
    auto_check_out_time: time | None = None
    is_active: bool
    create_by: UUID | None = None
    company_code: str | None = None
    created_at: datetime
    updated_at: datetime
