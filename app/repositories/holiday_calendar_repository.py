from datetime import date, datetime, timezone
from uuid import UUID

from sqlalchemy import and_, extract, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.enum import HolidayType
from app.domain.holiday_calendar.model import HolidayCalendar
from app.repositories.base.base_repository import BaseRepository


class HolidayCalendarRepository(BaseRepository[HolidayCalendar]):
    """Repository for HolidayCalendar persistence."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(HolidayCalendar, db)

    async def get_active_by_id(
        self, holiday_calendar_id: UUID
    ) -> HolidayCalendar | None:
        stmt = select(HolidayCalendar).where(
            HolidayCalendar.id == holiday_calendar_id,
            HolidayCalendar.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_duplicate(
        self,
        holiday_date: date,
        company_code: str | None = None,
        branch_id: UUID | None = None,
        exclude_id: UUID | None = None,
    ) -> HolidayCalendar | None:
        stmt = select(HolidayCalendar).where(
            HolidayCalendar.holiday_date == holiday_date,
            HolidayCalendar.deleted_at.is_(None),
        )
        if company_code is not None:
            stmt = stmt.where(HolidayCalendar.company_code == company_code)
        if branch_id is not None:
            stmt = stmt.where(HolidayCalendar.branch_id == branch_id)
        else:
            stmt = stmt.where(HolidayCalendar.branch_id.is_(None))
        if exclude_id is not None:
            stmt = stmt.where(HolidayCalendar.id != exclude_id)

        result = await self.db.execute(stmt.limit(1))
        return result.scalar_one_or_none()

    async def get_for_date(
        self,
        target_date: date,
        company_code: str | None = None,
        branch_id: UUID | None = None,
    ) -> HolidayCalendar | None:
        """Return an active holiday matching target_date (exact or recurring annual)."""
        date_match = or_(
            HolidayCalendar.holiday_date == target_date,
            and_(
                HolidayCalendar.is_recurring.is_(True),
                extract("month", HolidayCalendar.holiday_date) == target_date.month,
                extract("day", HolidayCalendar.holiday_date) == target_date.day,
            ),
        )
        stmt = select(HolidayCalendar).where(
            HolidayCalendar.deleted_at.is_(None),
            HolidayCalendar.is_active.is_(True),
            date_match,
        )
        if company_code is not None:
            stmt = stmt.where(HolidayCalendar.company_code == company_code)
        if branch_id is not None:
            stmt = stmt.where(
                or_(
                    HolidayCalendar.branch_id.is_(None),
                    HolidayCalendar.branch_id == branch_id,
                )
            )
        else:
            stmt = stmt.where(HolidayCalendar.branch_id.is_(None))

        result = await self.db.execute(stmt.limit(1))
        return result.scalar_one_or_none()

    async def list_active(
        self,
        skip: int = 0,
        limit: int = 100,
        holiday_type: HolidayType | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
        branch_id: UUID | None = None,
        is_active: bool | None = None,
        company_code: str | None = None,
    ) -> list[HolidayCalendar]:
        stmt = select(HolidayCalendar).where(HolidayCalendar.deleted_at.is_(None))
        if holiday_type is not None:
            stmt = stmt.where(HolidayCalendar.holiday_type == holiday_type)
        if date_from is not None:
            stmt = stmt.where(HolidayCalendar.holiday_date >= date_from)
        if date_to is not None:
            stmt = stmt.where(HolidayCalendar.holiday_date <= date_to)
        if branch_id is not None:
            stmt = stmt.where(
                or_(
                    HolidayCalendar.branch_id.is_(None),
                    HolidayCalendar.branch_id == branch_id,
                )
            )
        if is_active is not None:
            stmt = stmt.where(HolidayCalendar.is_active.is_(is_active))
        if company_code is not None:
            stmt = stmt.where(HolidayCalendar.company_code == company_code)

        stmt = (
            stmt.order_by(
                HolidayCalendar.holiday_date.asc(),
                HolidayCalendar.name.asc(),
            )
            .offset(skip)
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def soft_delete(self, holiday: HolidayCalendar) -> None:
        holiday.deleted_at = datetime.now(timezone.utc)
        holiday.is_active = False
        await self.db.commit()
