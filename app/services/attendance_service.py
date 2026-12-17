from datetime import date, datetime, timezone
from uuid import UUID
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from app.core.enum import AttendanceStatus
from app.core.exception import BadRequestException, ConflictException, NotFoundException
from app.domain.attendance.model import Attendance
from app.domain.attendance.schema import (
    AttendanceCheckInRequest,
    AttendanceCheckOutRequest,
    AttendanceCreateRequest,
    AttendanceUpdateRequest,
)
from app.domain.work_schedule.model import WorkSchedule
from app.repositories.attendance_repository import AttendanceRepository
from app.repositories.employee_work_schedule_repository import (
    EmployeeWorkScheduleRepository,
)
from app.repositories.holiday_calendar_repository import HolidayCalendarRepository
from app.repositories.work_schedule_repository import WorkScheduleRepository
from app.services.base.base_service import BaseService


class AttendanceService(BaseService[Attendance, AttendanceRepository]):
    """Business logic for Attendance check-in, check-out, and record management."""

    def __init__(
        self,
        repo: AttendanceRepository,
        employee_schedule_repo: EmployeeWorkScheduleRepository | None = None,
        work_schedule_repo: WorkScheduleRepository | None = None,
        holiday_repo: HolidayCalendarRepository | None = None,
    ) -> None:
        super().__init__(repo, entity_name="Attendance")
        self.employee_schedule_repo = employee_schedule_repo
        self.work_schedule_repo = work_schedule_repo
        self.holiday_repo = holiday_repo

    @staticmethod
    def _ensure_aware(dt: datetime) -> datetime:
        if dt.tzinfo is None:
            return dt.replace(tzinfo=timezone.utc)
        return dt

    @staticmethod
    def _to_local(dt: datetime, tz_name: str) -> datetime:
        aware = AttendanceService._ensure_aware(dt)
        try:
            tz = ZoneInfo(tz_name)
        except ZoneInfoNotFoundError:
            tz = timezone.utc
        return aware.astimezone(tz)

    async def _resolve_schedule(
        self,
        employee_id: UUID,
        target_date: date,
        company_code: str | None = None,
    ) -> WorkSchedule | None:
        if self.employee_schedule_repo is not None:
            assignment = await self.employee_schedule_repo.get_active_for_employee_on_date(
                employee_id=employee_id,
                target_date=target_date,
                company_code=company_code,
            )
            if assignment is not None and assignment.work_schedule is not None:
                return assignment.work_schedule

        if self.work_schedule_repo is not None:
            schedules = await self.work_schedule_repo.list_active(
                is_active=True,
                company_code=company_code,
                limit=50,
            )
            for schedule in schedules:
                if schedule.is_default:
                    return schedule
        return None

    async def get_attendance(self, attendance_id: UUID) -> Attendance:
        record = await self.repo.get_active_by_id(attendance_id)
        if record is None:
            raise NotFoundException("Attendance record not found.")
        return record

    async def list_attendances(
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
        return await self.repo.list_active(
            skip=skip,
            limit=limit,
            employee_id=employee_id,
            status=status,
            date_from=date_from,
            date_to=date_to,
            is_active=is_active,
            company_code=company_code,
        )

    async def check_in(
        self,
        payload: AttendanceCheckInRequest,
        create_by: UUID,
        company_code: str | None = None,
    ) -> Attendance:
        check_in_at = self._ensure_aware(payload.check_in_at or datetime.now(timezone.utc))
        initial_date = payload.attendance_date or self._to_local(
            check_in_at, "Asia/Phnom_Penh"
        ).date()

        schedule = await self._resolve_schedule(
            employee_id=payload.employee_id,
            target_date=initial_date,
            company_code=company_code,
        )
        tz_name = schedule.timezone if schedule is not None else "Asia/Phnom_Penh"
        local_check_in = self._to_local(check_in_at, tz_name)
        attendance_date = payload.attendance_date or local_check_in.date()

        existing = await self.repo.get_by_employee_and_date(
            employee_id=payload.employee_id,
            attendance_date=attendance_date,
        )
        if existing is not None:
            raise ConflictException("Employee has already checked in for this date.")

        holiday = (
            await self.holiday_repo.get_for_date(
                target_date=attendance_date,
                company_code=company_code,
            )
            if self.holiday_repo is not None
            else None
        )

        status_val = AttendanceStatus.HOLIDAY if holiday is not None else AttendanceStatus.PRESENT
        late_minutes = 0
        if holiday is None and schedule is not None and not schedule.is_flexible:
            scheduled_start = datetime.combine(
                attendance_date,
                schedule.start_time,
                tzinfo=local_check_in.tzinfo,
            )
            diff_minutes = int((local_check_in - scheduled_start).total_seconds() // 60)
            if diff_minutes > schedule.grace_late_minutes:
                late_minutes = diff_minutes
                status_val = AttendanceStatus.LATE

        record = Attendance(
            employee_id=payload.employee_id,
            work_schedule_id=schedule.id if schedule is not None else None,
            attendance_date=attendance_date,
            check_in_at=check_in_at,
            check_in_source=payload.source,
            check_in_latitude=payload.latitude,
            check_in_longitude=payload.longitude,
            check_in_note=payload.note,
            status=status_val,
            late_minutes=late_minutes,
            create_by=create_by,
            company_code=company_code,
        )
        return await self.repo.create(record)

    async def check_out(
        self,
        payload: AttendanceCheckOutRequest,
        company_code: str | None = None,
    ) -> Attendance:
        check_out_at = self._ensure_aware(payload.check_out_at or datetime.now(timezone.utc))
        lookup_date = payload.attendance_date or self._to_local(
            check_out_at, "Asia/Phnom_Penh"
        ).date()

        record = await self.repo.get_by_employee_and_date(
            employee_id=payload.employee_id,
            attendance_date=lookup_date,
        )
        if record is None or record.check_in_at is None:
            raise NotFoundException(
                "No check-in record found for this employee on this date."
            )
        if record.check_out_at is not None:
            raise ConflictException("Employee has already checked out for this date.")

        check_in_at = self._ensure_aware(record.check_in_at)
        if check_out_at < check_in_at:
            raise BadRequestException("check_out_at must be on or after check_in_at.")

        schedule = record.work_schedule
        if schedule is None:
            schedule = await self._resolve_schedule(
                employee_id=payload.employee_id,
                target_date=record.attendance_date,
                company_code=company_code,
            )

        gross_minutes = max(0, int((check_out_at - check_in_at).total_seconds() // 60))
        break_minutes = schedule.break_minutes if schedule is not None else 0
        worked_minutes = (
            max(0, gross_minutes - break_minutes)
            if gross_minutes > break_minutes
            else gross_minutes
        )

        early_leave_minutes = 0
        overtime_minutes = 0
        if schedule is not None and not schedule.is_flexible:
            local_check_out = self._to_local(check_out_at, schedule.timezone)
            scheduled_end = datetime.combine(
                record.attendance_date,
                schedule.end_time,
                tzinfo=local_check_out.tzinfo,
            )
            early_diff = int((scheduled_end - local_check_out).total_seconds() // 60)
            if early_diff > schedule.early_leave_minutes:
                early_leave_minutes = early_diff
            overtime_diff = int((local_check_out - scheduled_end).total_seconds() // 60)
            if overtime_diff > 0:
                overtime_minutes = overtime_diff

        return await self.repo.update(
            record,
            {
                "check_out_at": check_out_at,
                "check_out_source": payload.source,
                "check_out_latitude": payload.latitude,
                "check_out_longitude": payload.longitude,
                "check_out_note": payload.note,
                "worked_minutes": worked_minutes,
                "early_leave_minutes": early_leave_minutes,
                "overtime_minutes": overtime_minutes,
            },
        )

    async def create_attendance(
        self,
        payload: AttendanceCreateRequest,
        create_by: UUID,
        company_code: str | None = None,
    ) -> Attendance:
        existing = await self.repo.get_by_employee_and_date(
            employee_id=payload.employee_id,
            attendance_date=payload.attendance_date,
        )
        if existing is not None:
            raise ConflictException(
                "Attendance record already exists for this employee and date."
            )

        if payload.work_schedule_id is not None and self.work_schedule_repo is not None:
            schedule = await self.work_schedule_repo.get_active_by_id(
                payload.work_schedule_id
            )
            if schedule is None:
                raise NotFoundException("Work schedule not found.")

        data = payload.model_dump()
        data["create_by"] = create_by
        data["company_code"] = company_code
        record = Attendance(**data)
        return await self.repo.create(record)

    async def update_attendance(
        self,
        attendance_id: UUID,
        payload: AttendanceUpdateRequest,
    ) -> Attendance:
        record = await self.get_attendance(attendance_id)
        data = payload.model_dump(exclude_unset=True)

        if (
            "work_schedule_id" in data
            and data["work_schedule_id"] is not None
            and self.work_schedule_repo is not None
        ):
            schedule = await self.work_schedule_repo.get_active_by_id(
                data["work_schedule_id"]
            )
            if schedule is None:
                raise NotFoundException("Work schedule not found.")

        next_in = data.get("check_in_at", record.check_in_at)
        next_out = data.get("check_out_at", record.check_out_at)
        if next_in is not None and next_out is not None:
            if self._ensure_aware(next_out) < self._ensure_aware(next_in):
                raise BadRequestException("check_out_at must be on or after check_in_at.")

        return await self.repo.update(record, data)

    async def delete_attendance(self, attendance_id: UUID) -> None:
        record = await self.get_attendance(attendance_id)
        await self.repo.soft_delete(record)
