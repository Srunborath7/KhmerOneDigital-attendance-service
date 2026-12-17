from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.setting.model import AttendanceSetting
from app.repositories.base.base_repository import BaseRepository


class AttendanceSettingRepository(BaseRepository[AttendanceSetting]):
    """Repository for AttendanceSetting persistence."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(AttendanceSetting, db)

    async def get_active_by_id(self, setting_id: UUID) -> AttendanceSetting | None:
        stmt = select(AttendanceSetting).where(
            AttendanceSetting.id == setting_id,
            AttendanceSetting.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_scope(
        self,
        company_code: str | None = None,
        branch_id: UUID | None = None,
        exclude_id: UUID | None = None,
    ) -> AttendanceSetting | None:
        stmt = select(AttendanceSetting).where(AttendanceSetting.deleted_at.is_(None))
        if company_code is not None:
            stmt = stmt.where(AttendanceSetting.company_code == company_code)
        if branch_id is None:
            stmt = stmt.where(AttendanceSetting.branch_id.is_(None))
        else:
            stmt = stmt.where(AttendanceSetting.branch_id == branch_id)
        if exclude_id is not None:
            stmt = stmt.where(AttendanceSetting.id != exclude_id)

        result = await self.db.execute(stmt.limit(1))
        return result.scalar_one_or_none()

    async def get_effective(
        self,
        company_code: str | None = None,
        branch_id: UUID | None = None,
    ) -> AttendanceSetting | None:
        if branch_id is not None:
            branch_setting = await self.get_by_scope(
                company_code=company_code,
                branch_id=branch_id,
            )
            if branch_setting is not None and branch_setting.is_active:
                return branch_setting

        company_setting = await self.get_by_scope(
            company_code=company_code,
            branch_id=None,
        )
        if company_setting is not None and company_setting.is_active:
            return company_setting
        return None

    async def list_active(
        self,
        skip: int = 0,
        limit: int = 100,
        branch_id: UUID | None = None,
        is_active: bool | None = None,
        company_code: str | None = None,
    ) -> list[AttendanceSetting]:
        stmt = select(AttendanceSetting).where(AttendanceSetting.deleted_at.is_(None))
        if branch_id is not None:
            stmt = stmt.where(AttendanceSetting.branch_id == branch_id)
        if is_active is not None:
            stmt = stmt.where(AttendanceSetting.is_active.is_(is_active))
        if company_code is not None:
            stmt = stmt.where(AttendanceSetting.company_code == company_code)

        stmt = (
            stmt.order_by(AttendanceSetting.branch_id.asc().nulls_first())
            .offset(skip)
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def soft_delete(self, setting: AttendanceSetting) -> None:
        setting.deleted_at = datetime.now(timezone.utc)
        setting.is_active = False
        await self.db.commit()
