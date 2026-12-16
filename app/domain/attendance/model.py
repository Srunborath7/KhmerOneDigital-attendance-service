import uuid

from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.core.database import Base
from app.core.enum import AttendanceStatus, CheckInSource


class Attendance(Base):
    """Daily employee attendance record."""

    __tablename__ = "attendances"
    __table_args__ = (
        UniqueConstraint(
            "employee_id",
            "attendance_date",
            name="uq_attendances_employee_date",
        ),
    )

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=text("gen_random_uuid()"),
    )
    employee_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    work_schedule_id = Column(
        UUID(as_uuid=True),
        ForeignKey("work_schedules.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    attendance_date = Column(Date, nullable=False, index=True)

    # Check-in / Check-out
    check_in_at = Column(DateTime(timezone=True), nullable=True)
    check_out_at = Column(DateTime(timezone=True), nullable=True)
    check_in_source = Column(
        Enum(CheckInSource, name="check_in_source", native_enum=False, length=24),
        default=CheckInSource.WEB,
        server_default=text("'web'"),
        nullable=False,
    )
    check_out_source = Column(
        Enum(CheckInSource, name="check_out_source", native_enum=False, length=24),
        nullable=True,
    )
    check_in_latitude = Column(Float, nullable=True)
    check_in_longitude = Column(Float, nullable=True)
    check_out_latitude = Column(Float, nullable=True)
    check_out_longitude = Column(Float, nullable=True)
    check_in_note = Column(String(255), nullable=True)
    check_out_note = Column(String(255), nullable=True)

    # Evaluated attendance status & durations
    status = Column(
        Enum(AttendanceStatus, name="attendance_status", native_enum=False, length=24),
        default=AttendanceStatus.PRESENT,
        server_default=text("'present'"),
        nullable=False,
        index=True,
    )
    late_minutes = Column(Integer, default=0, server_default=text("0"), nullable=False)
    early_leave_minutes = Column(Integer, default=0, server_default=text("0"), nullable=False)
    worked_minutes = Column(Integer, default=0, server_default=text("0"), nullable=False)
    overtime_minutes = Column(Integer, default=0, server_default=text("0"), nullable=False)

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

    work_schedule = relationship("WorkSchedule", lazy="selectin")
