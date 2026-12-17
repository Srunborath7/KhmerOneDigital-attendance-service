from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.check_in_location.model import CheckInLocation
from app.repositories.base.base_repository import BaseRepository


class CheckInLocationRepository(BaseRepository[CheckInLocation]):
    """Repository for CheckInLocation persistence."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(CheckInLocation, db)

    async def get_active_by_id(self, location_id: UUID) -> CheckInLocation | None:
        stmt = select(CheckInLocation).where(
            CheckInLocation.id == location_id,
            CheckInLocation.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_name(
        self,
        name: str,
        company_code: str | None = None,
        exclude_id: UUID | None = None,
    ) -> CheckInLocation | None:
        stmt = select(CheckInLocation).where(
            CheckInLocation.name == name,
            CheckInLocation.deleted_at.is_(None),
        )
        if company_code is not None:
            stmt = stmt.where(CheckInLocation.company_code == company_code)
        if exclude_id is not None:
            stmt = stmt.where(CheckInLocation.id != exclude_id)

        result = await self.db.execute(stmt.limit(1))
        return result.scalar_one_or_none()

    async def clear_default(
        self,
        company_code: str | None = None,
        exclude_id: UUID | None = None,
    ) -> None:
        stmt = (
            update(CheckInLocation)
            .where(
                CheckInLocation.deleted_at.is_(None),
                CheckInLocation.is_default.is_(True),
            )
            .values(is_default=False)
        )
        if company_code is not None:
            stmt = stmt.where(CheckInLocation.company_code == company_code)
        if exclude_id is not None:
            stmt = stmt.where(CheckInLocation.id != exclude_id)
        await self.db.execute(stmt)

    async def list_active(
        self,
        skip: int = 0,
        limit: int = 100,
        branch_id: UUID | None = None,
        department_id: UUID | None = None,
        is_active: bool | None = None,
        company_code: str | None = None,
    ) -> list[CheckInLocation]:
        stmt = select(CheckInLocation).where(CheckInLocation.deleted_at.is_(None))
        if branch_id is not None:
            stmt = stmt.where(CheckInLocation.branch_id == branch_id)
        if department_id is not None:
            stmt = stmt.where(CheckInLocation.department_id == department_id)
        if is_active is not None:
            stmt = stmt.where(CheckInLocation.is_active.is_(is_active))
        if company_code is not None:
            stmt = stmt.where(CheckInLocation.company_code == company_code)

        stmt = (
            stmt.order_by(CheckInLocation.is_default.desc(), CheckInLocation.name.asc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def soft_delete(self, location: CheckInLocation) -> None:
        location.deleted_at = datetime.now(timezone.utc)
        location.is_active = False
        location.is_default = False
        await self.db.commit()
