from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.event.model import Event, EventType
from app.repositories.base.base_repository import BaseRepository


class EventRepository(BaseRepository[Event]):
    """Repository for Event persistence."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(Event, db)

    async def get_active_by_id(self, event_id: UUID) -> Event | None:
        stmt = select(Event).where(
            Event.id == event_id,
            Event.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_active(
        self,
        skip: int = 0,
        limit: int = 100,
        event_type_id: UUID | None = None,
        branch_id: UUID | None = None,
        department_id: UUID | None = None,
        start_from: datetime | None = None,
        end_to: datetime | None = None,
        is_active: bool | None = None,
        company_code: str | None = None,
    ) -> list[Event]:
        stmt = select(Event).where(Event.deleted_at.is_(None))
        if event_type_id is not None:
            stmt = stmt.where(Event.event_type_id == event_type_id)
        if branch_id is not None:
            stmt = stmt.where(Event.branch_id == branch_id)
        if department_id is not None:
            stmt = stmt.where(Event.department_id == department_id)
        if start_from is not None:
            stmt = stmt.where(Event.end_at >= start_from)
        if end_to is not None:
            stmt = stmt.where(Event.start_at <= end_to)
        if is_active is not None:
            stmt = stmt.where(Event.is_active.is_(is_active))
        if company_code is not None:
            stmt = stmt.where(Event.company_code == company_code)

        stmt = (
            stmt.order_by(Event.start_at.asc(), Event.title.asc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def soft_delete(self, event: Event) -> None:
        event.deleted_at = datetime.now(timezone.utc)
        event.is_active = False
        await self.db.commit()


class EventTypeRepository(BaseRepository[EventType]):
    """Repository for EventType persistence."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(EventType, db)

    async def get_active_by_id(self, event_type_id: UUID) -> EventType | None:
        stmt = select(EventType).where(
            EventType.id == event_type_id,
            EventType.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_name(
        self,
        name: str,
        company_code: str | None = None,
        exclude_id: UUID | None = None,
    ) -> EventType | None:
        stmt = select(EventType).where(
            EventType.name == name,
            EventType.deleted_at.is_(None),
        )
        if company_code is not None:
            stmt = stmt.where(EventType.company_code == company_code)
        if exclude_id is not None:
            stmt = stmt.where(EventType.id != exclude_id)

        result = await self.db.execute(stmt.limit(1))
        return result.scalar_one_or_none()

    async def list_active(
        self,
        skip: int = 0,
        limit: int = 100,
        is_active: bool | None = None,
        company_code: str | None = None,
    ) -> list[EventType]:
        stmt = select(EventType).where(EventType.deleted_at.is_(None))
        if is_active is not None:
            stmt = stmt.where(EventType.is_active.is_(is_active))
        if company_code is not None:
            stmt = stmt.where(EventType.company_code == company_code)

        stmt = stmt.order_by(EventType.name.asc()).offset(skip).limit(limit)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def soft_delete(self, event_type: EventType) -> None:
        event_type.deleted_at = datetime.now(timezone.utc)
        event_type.is_active = False
        await self.db.commit()
