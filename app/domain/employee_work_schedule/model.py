import uuid

from sqlalchemy import Boolean, Column, Date, DateTime, ForeignKey, String, func, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.core.database import Base


class EmployeeWorkSchedule(Base):
    """Assignment linking an employee to a WorkSchedule over an effective date range."""

    __tablename__ = "employee_work_schedules"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=text("gen_random_uuid()"),
    )
    employee_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    work_schedule_id = Column(
        UUID(as_uuid=True),
        ForeignKey("work_schedules.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    effective_from = Column(Date, nullable=False, index=True)
    effective_to = Column(Date, nullable=True, index=True)
    notes = Column(String(255), nullable=True)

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
