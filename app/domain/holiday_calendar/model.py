import uuid

from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Enum,
    String,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import UUID

from app.core.database import Base
from app.core.enum import HolidayType


class HolidayCalendar(Base):
    """Holiday Calendar record defining public, company, or regional holidays."""

    __tablename__ = "holiday_calendars"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=text("gen_random_uuid()"),
    )
    name = Column(String(120), nullable=False, index=True)
    holiday_date = Column(Date, nullable=False, index=True)
    holiday_type = Column(
        Enum(HolidayType, name="holiday_type", native_enum=False, length=24),
        default=HolidayType.PUBLIC,
        server_default=text("'public'"),
        nullable=False,
        index=True,
    )
    is_paid = Column(Boolean, default=True, server_default=text("true"), nullable=False)
    is_recurring = Column(
        Boolean, default=False, server_default=text("false"), nullable=False
    )
    branch_id = Column(UUID(as_uuid=True), nullable=True, index=True)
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
