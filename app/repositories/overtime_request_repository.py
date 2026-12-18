from datetime import date, datetime, time, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.overtime_request.model import OvertimeRequest
from app.repositories.base.base_repository import BaseRepository


class OverTimeRequestRepository(BaseRepository[OvertimeRequest]):
    """Repository for Over Time Request persistence."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(OvertimeRequest, db)

    async def get_active_by_id(
        self, overtime_request_id: UUID
    ) -> OvertimeRequest | None:
        stmt = select(OvertimeRequest).where(
            OvertimeRequest.id == overtime_request_id,
            OvertimeRequest.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_overlapping(
        self,
        employee_id: UUID,
        overtime_date: date,
        start_time: time,
        end_time: time,
        company_code: str | None = None,
        exclude_id: UUID | None = None,
    ) -> OvertimeRequest | None:
        stmt = select(OvertimeRequest).where(
            OvertimeRequest.employee_id == employee_id,
            OvertimeRequest.overtime_date == overtime_date,
            OvertimeRequest.deleted_at.is_(None),
            OvertimeRequest.status.in_(("pending", "approved")),
            OvertimeRequest.start_time < end_time,
            OvertimeRequest.end_time > start_time,
        )
        if company_code is not None:
            stmt = stmt.where(OvertimeRequest.company_code == company_code)
        if exclude_id is not None:
            stmt = stmt.where(OvertimeRequest.id != exclude_id)

        result = await self.db.execute(stmt.limit(1))
        return result.scalar_one_or_none()

    async def list_active(
        self,
        skip: int = 0,
        limit: int = 100,
        employee_id: UUID | None = None,
        overtime_type: str | None = None,
        status: str | None = None,
        branch_id: UUID | None = None,
        department_id: UUID | None = None,
        start_from: date | None = None,
        end_to: date | None = None,
        company_code: str | None = None,
    ) -> list[OvertimeRequest]:
        stmt = select(OvertimeRequest).where(OvertimeRequest.deleted_at.is_(None))
        if employee_id is not None:
            stmt = stmt.where(OvertimeRequest.employee_id == employee_id)
        if overtime_type is not None:
            stmt = stmt.where(OvertimeRequest.overtime_type == overtime_type)
        if status is not None:
            stmt = stmt.where(OvertimeRequest.status == status)
        if branch_id is not None:
            stmt = stmt.where(OvertimeRequest.branch_id == branch_id)
        if department_id is not None:
            stmt = stmt.where(OvertimeRequest.department_id == department_id)
        if start_from is not None:
            stmt = stmt.where(OvertimeRequest.overtime_date >= start_from)
        if end_to is not None:
            stmt = stmt.where(OvertimeRequest.overtime_date <= end_to)
        if company_code is not None:
            stmt = stmt.where(OvertimeRequest.company_code == company_code)

        stmt = (
            stmt.order_by(
                OvertimeRequest.overtime_date.desc(),
                OvertimeRequest.start_time.desc(),
            )
            .offset(skip)
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def soft_delete(self, overtime_request: OvertimeRequest) -> None:
        overtime_request.deleted_at = datetime.now(timezone.utc)
        overtime_request.is_active = False
        await self.db.commit()
