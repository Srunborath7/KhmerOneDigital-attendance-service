from datetime import date
from uuid import UUID

from app.core.exception import BadRequestException, ConflictException, NotFoundException
from app.domain.employee_work_schedule import EmployeeWorkSchedule
from app.domain.employee_work_schedule.schema import (
    EmployeeWorkScheduleCreateRequest,
    EmployeeWorkScheduleUpdateRequest,
)
from app.repositories.employee_work_schedule_repository import EmployeeWorkScheduleRepository
from app.repositories.work_schedule_repository import WorkScheduleRepository
from app.services.base.base_service import BaseService


class EmployeeWorkScheduleService(
    BaseService[EmployeeWorkSchedule, EmployeeWorkScheduleRepository]
):
    """Business logic for Employee Work Schedule management."""

    def __init__(
        self,
        repo: EmployeeWorkScheduleRepository,
        work_schedule_repo: WorkScheduleRepository | None = None,
    ) -> None:
        super().__init__(repo, entity_name="EmployeeWorkSchedule")
        self.work_schedule_repo = work_schedule_repo

    async def get_assignment(self, assignment_id: UUID) -> EmployeeWorkSchedule:
        assignment = await self.repo.get_active_by_id(assignment_id)
        if assignment is None:
            raise NotFoundException("Employee work schedule not found.")
        return assignment

    async def list_assignments(
        self,
        skip: int = 0,
        limit: int = 100,
        employee_id: UUID | None = None,
        work_schedule_id: UUID | None = None,
        is_active: bool | None = None,
        company_code: str | None = None,
    ) -> list[EmployeeWorkSchedule]:
        return await self.repo.list_active(
            skip=skip,
            limit=limit,
            employee_id=employee_id,
            work_schedule_id=work_schedule_id,
            is_active=is_active,
            company_code=company_code,
        )

    async def get_active_for_employee(
        self,
        employee_id: UUID,
        target_date: date | None = None,
        company_code: str | None = None,
    ) -> EmployeeWorkSchedule:
        resolved_date = target_date or date.today()
        assignment = await self.repo.get_active_for_employee_on_date(
            employee_id=employee_id,
            target_date=resolved_date,
            company_code=company_code,
        )
        if assignment is None:
            raise NotFoundException(
                "No active work schedule assignment found for this employee."
            )
        return assignment

    async def create_assignment(
        self,
        payload: EmployeeWorkScheduleCreateRequest,
        create_by: UUID,
        company_code: str | None = None,
    ) -> EmployeeWorkSchedule:
        if self.work_schedule_repo is not None:
            schedule = await self.work_schedule_repo.get_active_by_id(
                payload.work_schedule_id
            )
            if schedule is None:
                raise NotFoundException("Work schedule not found.")

        if payload.is_active:
            overlap = await self.repo.find_overlapping(
                employee_id=payload.employee_id,
                effective_from=payload.effective_from,
                effective_to=payload.effective_to,
            )
            if overlap is not None:
                raise ConflictException(
                    "Employee already has an active work schedule overlapping these dates."
                )

        data = payload.model_dump()
        data["create_by"] = create_by
        data["company_code"] = company_code
        assignment = EmployeeWorkSchedule(**data)
        return await self.repo.create(assignment)

    async def update_assignment(
        self,
        assignment_id: UUID,
        payload: EmployeeWorkScheduleUpdateRequest,
    ) -> EmployeeWorkSchedule:
        assignment = await self.get_assignment(assignment_id)
        data = payload.model_dump(exclude_unset=True)

        if (
            "work_schedule_id" in data
            and data["work_schedule_id"] != assignment.work_schedule_id
            and self.work_schedule_repo is not None
        ):
            schedule = await self.work_schedule_repo.get_active_by_id(
                data["work_schedule_id"]
            )
            if schedule is None:
                raise NotFoundException("Work schedule not found.")

        next_from = data.get("effective_from", assignment.effective_from)
        next_to = (
            data["effective_to"]
            if "effective_to" in data
            else assignment.effective_to
        )
        if next_to is not None and next_to < next_from:
            raise BadRequestException("effective_to must be on or after effective_from.")

        next_active = data.get("is_active", assignment.is_active)
        if next_active:
            overlap = await self.repo.find_overlapping(
                employee_id=assignment.employee_id,
                effective_from=next_from,
                effective_to=next_to,
                exclude_id=assignment.id,
            )
            if overlap is not None:
                raise ConflictException(
                    "Employee already has an active work schedule overlapping these dates."
                )

        return await self.repo.update(assignment, data)

    async def delete_assignment(self, assignment_id: UUID) -> None:
        assignment = await self.get_assignment(assignment_id)
        await self.repo.soft_delete(assignment)
