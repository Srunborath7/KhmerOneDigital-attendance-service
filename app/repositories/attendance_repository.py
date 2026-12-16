from datetime import date, datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.enum import AttendanceStatus
from app.domain.attendance.model import Attendance
from app.repositories.base.base_repository import BaseRepository


class AttendanceRepository(BaseRepository[Attendance]):
    """Repository for Attendance persistence."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(Attendance, db)

    async def get_active_by_id(self, attendance_id: UUID) -> Attendance | None:
        stmt = select(Attendance).where(
            Attendance.id == attendance_id,
            Attendance.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_employee_and_date(
        self,
        employee_id: UUID,
        attendance_date: date,
    ) -> Attendance | None:
        stmt = select(Attendance).where(
            Attendance.employee_id == employee_id,
            Attendance.attendance_date == attendance_date,
            Attendance.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_active(
        self,
        skip: int = 0,
        limit: int = 100,
        employee_id: UUID | None = None,
        status: AttendanceStatus | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
        is_active: bool | None = None,
        company_code: str | None = None,
    ) -> list[Attendance]:
        stmt = select(Attendance).where(Attendance.deleted_at.is_(None))
        if employee_id is not None:
            stmt = stmt.where(Attendance.employee_id == employee_id)
        if status is not None:
            stmt = stmt.where(Attendance.status == status)
        if date_from is not None:
            stmt = stmt.where(Attendance.attendance_date >= date_from)
        if date_to is not None:
            stmt = stmt.where(Attendance.attendance_date <= date_to)
        if is_active is not None:
            stmt = stmt.where(Attendance.is_active.is_(is_active))
        if company_code is not None:
            stmt = stmt.where(Attendance.company_code == company_code)

        stmt = (
            stmt.order_by(
                Attendance.attendance_date.desc(),
                Attendance.created_at.desc(),
            )
            .offset(skip)
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def soft_delete(self, attendance: Attendance) -> None:
        attendance.deleted_at = datetime.now(timezone.utc)
        attendance.is_active = False
        await self.db.commit()
