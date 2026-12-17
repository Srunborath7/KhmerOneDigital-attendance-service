import uuid

from sqlalchemy import Boolean, Column, Date, DateTime, ForeignKey, Numeric, String, func, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.core.database import Base


class LeaveType(Base):
    """Leave type configuration (e.g., Annual Leave, Sick Leave, Unpaid Leave)."""

    __tablename__ = "leave_types"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=text("gen_random_uuid()"),
    )
    name = Column(String(100), nullable=False, index=True)
    description = Column(String(255), nullable=True)
    default_days_per_year = Column(
        Numeric(5, 2),
        default=0,
        server_default=text("0"),
        nullable=False,
    )
    is_paid = Column(Boolean, default=True, server_default=text("true"), nullable=False)
    requires_attachment = Column(
        Boolean,
        default=False,
        server_default=text("false"),
        nullable=False,
    )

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


class LeaveRequest(Base):
    """Employee leave request with approval workflow."""

    __tablename__ = "leave_requests"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=text("gen_random_uuid()"),
    )
    employee_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    leave_type_id = Column(
        UUID(as_uuid=True),
        ForeignKey("leave_types.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    start_date = Column(Date, nullable=False, index=True)
    end_date = Column(Date, nullable=False, index=True)
    total_days = Column(Numeric(5, 2), nullable=False)
    is_half_day = Column(
        Boolean,
        default=False,
        server_default=text("false"),
        nullable=False,
    )
    half_day_period = Column(String(16), nullable=True)
    reason = Column(String(500), nullable=True)
    attachment_url = Column(String(500), nullable=True)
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

    leave_type = relationship("LeaveType", lazy="selectin")
