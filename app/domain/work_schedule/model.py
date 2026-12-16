import uuid

from sqlalchemy import Boolean, Column, DateTime, Integer, JSON, String, Time, func, text
from sqlalchemy.dialects.postgresql import UUID

from app.core.database import Base


class WorkSchedule(Base):
    """Work Schedule record defining shift hours, working days, and grace rules."""

    __tablename__ = "work_schedules"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=text("gen_random_uuid()"),
    )
    name = Column(String(100), nullable=False, index=True)
    code = Column(String(32), nullable=False, unique=True, index=True)
    description = Column(String(255), nullable=True)
    
    # Shift hours
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    break_start_time = Column(Time, nullable=True)
    break_end_time = Column(Time, nullable=True)
    break_minutes = Column(Integer, default=60, server_default=text("60"), nullable=False)

    # Attendance tolerance rules
    grace_late_minutes = Column(Integer, default=15, server_default=text("15"), nullable=False)
    early_leave_minutes = Column(Integer, default=0, server_default=text("0"), nullable=False)

    # Working days & behavior
    working_days = Column(
        JSON,
        nullable=False,
        default=lambda: ["mon", "tue", "wed", "thu", "fri"],
    )
    timezone = Column(
        String(64),
        nullable=False,
        default="Asia/Phnom_Penh",
        server_default=text("'Asia/Phnom_Penh'"),
    )
    is_default = Column(Boolean, default=False, server_default=text("false"), nullable=False)
    is_flexible = Column(Boolean, default=False, server_default=text("false"), nullable=False)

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