import uuid

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Integer,
    Numeric,
    String,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import UUID

from app.core.database import Base


class CheckInLocation(Base):
    """Allowed office or branch GPS geofence location for attendance check-in/out."""

    __tablename__ = "check_in_locations"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=text("gen_random_uuid()"),
    )
    name = Column(String(120), nullable=False, index=True)
    address = Column(String(255), nullable=True)
    latitude = Column(Numeric(10, 7), nullable=False)
    longitude = Column(Numeric(10, 7), nullable=False)
    radius_meters = Column(
        Integer,
        default=100,
        server_default=text("100"),
        nullable=False,
    )
    branch_id = Column(UUID(as_uuid=True), nullable=True, index=True)
    department_id = Column(UUID(as_uuid=True), nullable=True, index=True)
    is_default = Column(
        Boolean,
        default=False,
        server_default=text("false"),
        nullable=False,
    )
    description = Column(String(255), nullable=True)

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
