from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.work_schedule.model import WorkSchedule
from app.repositories.base.base_repository import BaseRepository


class WorkScheduleRepository(BaseRepository[WorkSchedule]):
    """Repository for WorkSchedule persistence."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(WorkSchedule, db)

    async def get_active_by_id(self, work_schedule_id: UUID) -> WorkSchedule | None:
        stmt = select(WorkSchedule).where(
            WorkSchedule.id == work_schedule_id,
            WorkSchedule.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_code(self, code: str) -> WorkSchedule | None:
        stmt = select(WorkSchedule).where(
            WorkSchedule.code == code,
            WorkSchedule.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_name(
        self,
        name: str,
        company_code: str | None = None,
    ) -> WorkSchedule | None:
        stmt = select(WorkSchedule).where(
            WorkSchedule.name == name,
            WorkSchedule.deleted_at.is_(None),
        )
        if company_code is not None:
            stmt = stmt.where(WorkSchedule.company_code == company_code)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_active(
        self,
        skip: int = 0,
        limit: int = 100,
        is_active: bool | None = None,
        company_code: str | None = None,
    ) -> list[WorkSchedule]:
        stmt = select(WorkSchedule).where(WorkSchedule.deleted_at.is_(None))
        if is_active is not None:
            stmt = stmt.where(WorkSchedule.is_active.is_(is_active))
        if company_code is not None:
            stmt = stmt.where(WorkSchedule.company_code == company_code)
        stmt = (
            stmt.order_by(WorkSchedule.is_default.desc(), WorkSchedule.name.asc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def clear_default_for_company(
        self,
        company_code: str | None,
        exclude_id: UUID | None = None,
    ) -> None:
        stmt = (
            update(WorkSchedule)
            .where(
                WorkSchedule.deleted_at.is_(None),
                WorkSchedule.is_default.is_(True),
            )
            .values(is_default=False)
        )
        if company_code is not None:
            stmt = stmt.where(WorkSchedule.company_code == company_code)
        if exclude_id is not None:
            stmt = stmt.where(WorkSchedule.id != exclude_id)
        await self.db.execute(stmt)

    async def soft_delete(self, work_schedule: WorkSchedule) -> None:
        work_schedule.deleted_at = datetime.now(timezone.utc)
        work_schedule.is_active = False
        work_schedule.is_default = False
        await self.db.commit()

    async def get_next_sequence_code(self, prefix: str = "WS-") -> str:
        stmt = (
            select(WorkSchedule.code)
            .where(WorkSchedule.code.like(f"{prefix}%"))
            .order_by(WorkSchedule.code.desc())
            .limit(1)
        )
        result = await self.db.execute(stmt)
        last_code = result.scalar_one_or_none()
        if not last_code:
            return f"{prefix}0001"

        suffix = last_code[len(prefix) :]
        next_num = int(suffix) + 1 if suffix.isdigit() else 1
        return f"{prefix}{next_num:04d}"
