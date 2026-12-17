from datetime import date, datetime, timezone
from decimal import Decimal
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.leave_request.model import LeaveRequest, LeaveType
from app.repositories.base.base_repository import BaseRepository


class LeaveRequestRepository(BaseRepository[LeaveRequest]):
    """Repository for Leave Request persistence."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(LeaveRequest, db)

    async def get_active_by_id(self, leave_request_id: UUID) -> LeaveRequest | None:
        stmt = select(LeaveRequest).where(
            LeaveRequest.id == leave_request_id,
            LeaveRequest.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_overlapping(
        self,
        employee_id: UUID,
        start_date: date,
        end_date: date,
        company_code: str | None = None,
        exclude_id: UUID | None = None,
    ) -> LeaveRequest | None:
        stmt = select(LeaveRequest).where(
            LeaveRequest.employee_id == employee_id,
            LeaveRequest.deleted_at.is_(None),
            LeaveRequest.status.in_(("pending", "approved")),
            LeaveRequest.start_date <= end_date,
            LeaveRequest.end_date >= start_date,
        )
        if company_code is not None:
            stmt = stmt.where(LeaveRequest.company_code == company_code)
        if exclude_id is not None:
            stmt = stmt.where(LeaveRequest.id != exclude_id)

        result = await self.db.execute(stmt.limit(1))
        return result.scalar_one_or_none()

    async def sum_used_days(
        self,
        employee_id: UUID,
        leave_type_id: UUID,
        year: int,
        company_code: str | None = None,
        exclude_id: UUID | None = None,
    ) -> Decimal:
        year_start = date(year, 1, 1)
        year_end = date(year, 12, 31)
        stmt = select(func.coalesce(func.sum(LeaveRequest.total_days), 0)).where(
            LeaveRequest.employee_id == employee_id,
            LeaveRequest.leave_type_id == leave_type_id,
            LeaveRequest.deleted_at.is_(None),
            LeaveRequest.status.in_(("pending", "approved")),
            LeaveRequest.start_date <= year_end,
            LeaveRequest.end_date >= year_start,
        )
        if company_code is not None:
            stmt = stmt.where(LeaveRequest.company_code == company_code)
        if exclude_id is not None:
            stmt = stmt.where(LeaveRequest.id != exclude_id)

        result = await self.db.execute(stmt)
        value = result.scalar_one()
        return Decimal(str(value))

    async def list_active(
        self,
        skip: int = 0,
        limit: int = 100,
        employee_id: UUID | None = None,
        leave_type_id: UUID | None = None,
        status: str | None = None,
        branch_id: UUID | None = None,
        department_id: UUID | None = None,
        start_from: date | None = None,
        end_to: date | None = None,
        company_code: str | None = None,
    ) -> list[LeaveRequest]:
        stmt = select(LeaveRequest).where(LeaveRequest.deleted_at.is_(None))
        if employee_id is not None:
            stmt = stmt.where(LeaveRequest.employee_id == employee_id)
        if leave_type_id is not None:
            stmt = stmt.where(LeaveRequest.leave_type_id == leave_type_id)
        if status is not None:
            stmt = stmt.where(LeaveRequest.status == status)
        if branch_id is not None:
            stmt = stmt.where(LeaveRequest.branch_id == branch_id)
        if department_id is not None:
            stmt = stmt.where(LeaveRequest.department_id == department_id)
        if start_from is not None:
            stmt = stmt.where(LeaveRequest.end_date >= start_from)
        if end_to is not None:
            stmt = stmt.where(LeaveRequest.start_date <= end_to)
        if company_code is not None:
            stmt = stmt.where(LeaveRequest.company_code == company_code)

        stmt = (
            stmt.order_by(LeaveRequest.start_date.desc(), LeaveRequest.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def soft_delete(self, leave_request: LeaveRequest) -> None:
        leave_request.deleted_at = datetime.now(timezone.utc)
        leave_request.is_active = False
        await self.db.commit()


class LeaveTypeRepository(BaseRepository[LeaveType]):
    """Repository for LeaveType persistence."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(LeaveType, db)

    async def get_active_by_id(self, leave_type_id: UUID) -> LeaveType | None:
        stmt = select(LeaveType).where(
            LeaveType.id == leave_type_id,
            LeaveType.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_name(
        self,
        name: str,
        company_code: str | None = None,
        exclude_id: UUID | None = None,
    ) -> LeaveType | None:
        stmt = select(LeaveType).where(
            LeaveType.name == name,
            LeaveType.deleted_at.is_(None),
        )
        if company_code is not None:
            stmt = stmt.where(LeaveType.company_code == company_code)
        if exclude_id is not None:
            stmt = stmt.where(LeaveType.id != exclude_id)

        result = await self.db.execute(stmt.limit(1))
        return result.scalar_one_or_none()

    async def list_active(
        self,
        skip: int = 0,
        limit: int = 100,
        is_active: bool | None = None,
        company_code: str | None = None,
    ) -> list[LeaveType]:
        stmt = select(LeaveType).where(LeaveType.deleted_at.is_(None))
        if is_active is not None:
            stmt = stmt.where(LeaveType.is_active.is_(is_active))
        if company_code is not None:
            stmt = stmt.where(LeaveType.company_code == company_code)

        stmt = stmt.order_by(LeaveType.name.asc()).offset(skip).limit(limit)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def soft_delete(self, leave_type: LeaveType) -> None:
        leave_type.deleted_at = datetime.now(timezone.utc)
        leave_type.is_active = False
        await self.db.commit()
