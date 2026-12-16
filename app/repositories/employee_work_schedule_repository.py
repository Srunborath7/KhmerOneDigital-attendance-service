from datetime import date, datetime, timezone
from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.employee_work_schedule import EmployeeWorkSchedule
from app.repositories.base.base_repository import BaseRepository


class EmployeeWorkScheduleRepository(BaseRepository[EmployeeWorkSchedule]):
    """Repository for EmployeeWorkSchedule persistence."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(EmployeeWorkSchedule, db)

    async def get_active_by_id(
        self, employee_work_schedule_id: UUID
    ) -> EmployeeWorkSchedule | None:
        stmt = select(EmployeeWorkSchedule).where(
            EmployeeWorkSchedule.id == employee_work_schedule_id,
            EmployeeWorkSchedule.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_active(
        self,
        skip: int = 0,
        limit: int = 100,
        employee_id: UUID | None = None,
        work_schedule_id: UUID | None = None,
        is_active: bool | None = None,
        company_code: str | None = None,
    ) -> list[EmployeeWorkSchedule]:
        stmt = select(EmployeeWorkSchedule).where(
            EmployeeWorkSchedule.deleted_at.is_(None)
        )
        if employee_id is not None:
            stmt = stmt.where(EmployeeWorkSchedule.employee_id == employee_id)
        if work_schedule_id is not None:
            stmt = stmt.where(EmployeeWorkSchedule.work_schedule_id == work_schedule_id)
        if is_active is not None:
            stmt = stmt.where(EmployeeWorkSchedule.is_active.is_(is_active))
        if company_code is not None:
            stmt = stmt.where(EmployeeWorkSchedule.company_code == company_code)

        stmt = (
            stmt.order_by(
                EmployeeWorkSchedule.effective_from.desc(),
                EmployeeWorkSchedule.created_at.desc(),
            )
            .offset(skip)
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_active_for_employee_on_date(
        self,
        employee_id: UUID,
        target_date: date,
        company_code: str | None = None,
    ) -> EmployeeWorkSchedule | None:
        stmt = select(EmployeeWorkSchedule).where(
            EmployeeWorkSchedule.employee_id == employee_id,
            EmployeeWorkSchedule.deleted_at.is_(None),
            EmployeeWorkSchedule.is_active.is_(True),
            EmployeeWorkSchedule.effective_from <= target_date,
            or_(
                EmployeeWorkSchedule.effective_to.is_(None),
                EmployeeWorkSchedule.effective_to >= target_date,
            ),
        )
        if company_code is not None:
            stmt = stmt.where(EmployeeWorkSchedule.company_code == company_code)

        stmt = stmt.order_by(EmployeeWorkSchedule.effective_from.desc()).limit(1)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def find_overlapping(
        self,
        employee_id: UUID,
        effective_from: date,
        effective_to: date | None,
        exclude_id: UUID | None = None,
    ) -> EmployeeWorkSchedule | None:
        stmt = select(EmployeeWorkSchedule).where(
            EmployeeWorkSchedule.employee_id == employee_id,
            EmployeeWorkSchedule.deleted_at.is_(None),
            EmployeeWorkSchedule.is_active.is_(True),
            or_(
                EmployeeWorkSchedule.effective_to.is_(None),
                EmployeeWorkSchedule.effective_to >= effective_from,
            ),
        )
        if effective_to is not None:
            stmt = stmt.where(EmployeeWorkSchedule.effective_from <= effective_to)
        if exclude_id is not None:
            stmt = stmt.where(EmployeeWorkSchedule.id != exclude_id)

        stmt = stmt.limit(1)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def has_assignments_for_schedule(self, work_schedule_id: UUID) -> bool:
        stmt = (
            select(EmployeeWorkSchedule.id)
            .where(
                EmployeeWorkSchedule.work_schedule_id == work_schedule_id,
                EmployeeWorkSchedule.deleted_at.is_(None),
            )
            .limit(1)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none() is not None

    async def soft_delete(self, assignment: EmployeeWorkSchedule) -> None:
        assignment.deleted_at = datetime.now(timezone.utc)
        assignment.is_active = False
        await self.db.commit()
