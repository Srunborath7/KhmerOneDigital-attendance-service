import uuid

from sqlalchemy import Boolean, Column, Date, DateTime, Numeric, String, Time, func, text
from sqlalchemy.dialects.postgresql import UUID

from app.core.database import Base


class OvertimeRequest(Base):
    """Employee overtime request with approval workflow."""

    __tablename__ = "overtime_requests"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=text("gen_random_uuid()"),
    )
    employee_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    overtime_date = Column(Date, nullable=False, index=True)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    total_hours = Column(Numeric(5, 2), nullable=False)
    overtime_type = Column(
        String(20),
        default="weekday",
        server_default=text("'weekday'"),
        nullable=False,
    )
    multiplier = Column(
        Numeric(4, 2),
        default=1.50,
        server_default=text("1.50"),
        nullable=False,
    )
    reason = Column(String(500), nullable=True)
    status = Column(
        String(20),
        default="pending",
        server_default=text("'pending'"),
        nullable=False,
        index=True,
    )
    reviewed_by = Column(UUID(as_uuid=True), nullable=True, index=True)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)
    review_note = Column(String(500), nullable=True)

    # Optional scope
    branch_id = Column(UUID(as_uuid=True), nullable=True, index=True)
    department_id = Column(UUID(as_uuid=True), nullable=True, index=True)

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
