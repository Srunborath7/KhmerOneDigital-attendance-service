from uuid import UUID

from app.core.exception import ConflictException, NotFoundException
from app.domain.work_schedule.model import WorkSchedule
from app.domain.work_schedule.schema import (
    WorkScheduleCreateRequest,
    WorkScheduleUpdateRequest,
)
from app.repositories.work_schedule_repository import WorkScheduleRepository
from app.services.base.base_service import BaseService


class WorkScheduleService(BaseService[WorkSchedule, WorkScheduleRepository]):
    """Business logic for WorkSchedule management."""

    def __init__(self, repo: WorkScheduleRepository) -> None:
        super().__init__(repo, entity_name="WorkSchedule")

    async def get_work_schedule(self, work_schedule_id: UUID) -> WorkSchedule:
        schedule = await self.repo.get_active_by_id(work_schedule_id)
        if schedule is None:
            raise NotFoundException("Work schedule not found.")
        return schedule

    async def list_work_schedules(
        self,
        skip: int = 0,
        limit: int = 100,
        is_active: bool | None = None,
        company_code: str | None = None,
    ) -> list[WorkSchedule]:
        return await self.repo.list_active(
            skip=skip,
            limit=limit,
            is_active=is_active,
            company_code=company_code,
        )

    async def create_work_schedule(
        self,
        payload: WorkScheduleCreateRequest,
        create_by: UUID,
        company_code: str | None = None,
    ) -> WorkSchedule:
        existing = await self.repo.get_by_name(payload.name, company_code=company_code)
        if existing is not None:
            raise ConflictException("Work schedule name already exists.")

        data = payload.model_dump()
        data["code"] = await self.repo.get_next_sequence_code()
        data["create_by"] = create_by
        data["company_code"] = company_code

        if data.get("is_default"):
            await self.repo.clear_default_for_company(company_code)

        schedule = WorkSchedule(**data)
        return await self.repo.create(schedule)

    async def update_work_schedule(
        self,
        work_schedule_id: UUID,
        payload: WorkScheduleUpdateRequest,
    ) -> WorkSchedule:
        schedule = await self.get_work_schedule(work_schedule_id)
        data = payload.model_dump(exclude_unset=True)

        if "name" in data and data["name"] != schedule.name:
            existing = await self.repo.get_by_name(
                data["name"],
                company_code=schedule.company_code,
            )
            if existing is not None:
                raise ConflictException("Work schedule name already exists.")

        if data.get("is_default"):
            await self.repo.clear_default_for_company(
                schedule.company_code,
                exclude_id=schedule.id,
            )

        return await self.repo.update(schedule, data)

    async def delete_work_schedule(self, work_schedule_id: UUID) -> None:
        schedule = await self.get_work_schedule(work_schedule_id)
        await self.repo.soft_delete(schedule)
