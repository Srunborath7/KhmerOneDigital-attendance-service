import uuid

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Time, func, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.core.database import Base


class AttendanceSetting(Base):
    """Company or branch-level attendance policy settings."""

    __tablename__ = "attendance_settings"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=text("gen_random_uuid()"),
    )
    branch_id = Column(UUID(as_uuid=True), nullable=True, index=True)

    # Location & device policies
    require_gps = Column(Boolean, default=False, server_default=text("false"), nullable=False)
    enforce_geofence = Column(
        Boolean,
        default=False,
        server_default=text("false"),
        nullable=False,
    )
    allow_remote_check_in = Column(
        Boolean,
        default=True,
        server_default=text("true"),
        nullable=False,
    )
    allow_mobile_check_in = Column(
        Boolean,
        default=True,
        server_default=text("true"),
        nullable=False,
    )
    allow_web_check_in = Column(
        Boolean,
        default=True,
        server_default=text("true"),
        nullable=False,
    )

    # Schedule & auto check-out policies
    default_work_schedule_id = Column(
        UUID(as_uuid=True),
        ForeignKey("work_schedules.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    default_grace_minutes = Column(
        Integer,
        default=15,
        server_default=text("15"),
        nullable=False,
    )
    auto_check_out_enabled = Column(
        Boolean,
        default=False,
        server_default=text("false"),
        nullable=False,
    )
    auto_check_out_time = Column(Time, nullable=True)

    # Standard tenant & audit fields
    is_active = Column(Boolean, default=True, server_default=text("true"), nullable=False)
    create_by = Column(UUID(as_uuid=True), nullable=True, index=True)
    company_code = Column(String(64), nullable=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
    deleted_at = Column(DateTime(timezone=True), nullable=True)

    default_work_schedule = relationship("WorkSchedule", lazy="selectin")
