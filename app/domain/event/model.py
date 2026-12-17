import uuid

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, String, func, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.core.database import Base


class EventType(Base):
    """Dynamic event type classification (e.g., Meeting, Training, Company Event)."""

    __tablename__ = "event_types"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=text("gen_random_uuid()"),
    )
    name = Column(String(100), nullable=False, index=True)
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


class Event(Base):
    """Company or team calendar event record."""

    __tablename__ = "events"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=text("gen_random_uuid()"),
    )
    title = Column(String(150), nullable=False, index=True)
    event_type_id = Column(
        UUID(as_uuid=True),
        ForeignKey("event_types.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    description = Column(String(500), nullable=True)
    location = Column(String(200), nullable=True)
    start_at = Column(DateTime(timezone=True), nullable=False, index=True)
    end_at = Column(DateTime(timezone=True), nullable=False, index=True)
    is_all_day = Column(Boolean, default=False, server_default=text("false"), nullable=False)
    color = Column(String(20), nullable=True, server_default=text("'#2563EB'"))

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

    event_type = relationship("EventType", lazy="selectin")
