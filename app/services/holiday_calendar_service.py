from datetime import date
from uuid import UUID

from app.core.enum import HolidayType
from app.core.exception import ConflictException, NotFoundException
from app.domain.holiday_calendar.model import HolidayCalendar
from app.domain.holiday_calendar.schema import (
    HolidayCalendarCreateRequest,
    HolidayCalendarUpdateRequest,
    HolidayPresetItem,
)
from app.modules.cambodia_holidays import fetch_cambodia_holidays
from app.repositories.holiday_calendar_repository import HolidayCalendarRepository
from app.services.base.base_service import BaseService


class HolidayCalendarService(
    BaseService[HolidayCalendar, HolidayCalendarRepository]
):
    """Business logic for HolidayCalendar management."""

    def __init__(self, repo: HolidayCalendarRepository) -> None:
        super().__init__(repo, entity_name="HolidayCalendar")

    async def get_holiday(self, holiday_id: UUID) -> HolidayCalendar:
        holiday = await self.repo.get_active_by_id(holiday_id)
        if holiday is None:
            raise NotFoundException("Holiday calendar entry not found.")
        return holiday

    async def list_holidays(
        self,
        skip: int = 0,
        limit: int = 100,
        holiday_type: HolidayType | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
        branch_id: UUID | None = None,
        is_active: bool | None = None,
        company_code: str | None = None,
    ) -> list[HolidayCalendar]:
        return await self.repo.list_active(
            skip=skip,
            limit=limit,
            holiday_type=holiday_type,
            date_from=date_from,
            date_to=date_to,
            branch_id=branch_id,
            is_active=is_active,
            company_code=company_code,
        )

    async def get_holiday_for_date(
        self,
        target_date: date,
        company_code: str | None = None,
        branch_id: UUID | None = None,
    ) -> HolidayCalendar | None:
        return await self.repo.get_for_date(
            target_date=target_date,
            company_code=company_code,
            branch_id=branch_id,
        )

    async def create_holiday(
        self,
        payload: HolidayCalendarCreateRequest,
        create_by: UUID,
        company_code: str | None = None,
    ) -> HolidayCalendar:
        existing = await self.repo.get_duplicate(
            holiday_date=payload.holiday_date,
            company_code=company_code,
            branch_id=payload.branch_id,
        )
        if existing is not None:
            raise ConflictException("A holiday already exists for this date.")

        data = payload.model_dump()
        data["name"] = payload.name.strip()
        data["create_by"] = create_by
        data["company_code"] = company_code
        holiday = HolidayCalendar(**data)
        return await self.repo.create(holiday)

    async def update_holiday(
        self,
        holiday_id: UUID,
        payload: HolidayCalendarUpdateRequest,
    ) -> HolidayCalendar:
        holiday = await self.get_holiday(holiday_id)
        data = payload.model_dump(exclude_unset=True)

        if "name" in data and data["name"] is not None:
            data["name"] = data["name"].strip()

        next_date = data.get("holiday_date", holiday.holiday_date)
        next_branch = (
            data["branch_id"] if "branch_id" in data else holiday.branch_id
        )
        existing = await self.repo.get_duplicate(
            holiday_date=next_date,
            company_code=holiday.company_code,
            branch_id=next_branch,
            exclude_id=holiday.id,
        )
        if existing is not None:
            raise ConflictException("A holiday already exists for this date.")

        return await self.repo.update(holiday, data)

    async def delete_holiday(self, holiday_id: UUID) -> None:
        holiday = await self.get_holiday(holiday_id)
        await self.repo.soft_delete(holiday)

    async def get_khmer_presets(self, year: int) -> list[HolidayPresetItem]:
        items = await fetch_cambodia_holidays(year)
        return [HolidayPresetItem(**item) for item in items]

    async def import_khmer_holidays(
        self,
        year: int,
        create_by: UUID,
        company_code: str | None = None,
    ) -> list[HolidayCalendar]:
        presets = await self.get_khmer_presets(year)
        created: list[HolidayCalendar] = []
        for item in presets:
            existing_on_date = await self.repo.get_for_date(
                target_date=item.holiday_date,
                company_code=company_code,
            )
            if existing_on_date is not None:
                continue
            holiday = HolidayCalendar(
                name=item.name,
                holiday_date=item.holiday_date,
                holiday_type=item.holiday_type,
                is_paid=item.is_paid,
                is_recurring=item.is_recurring,
                create_by=create_by,
                company_code=company_code,
            )
            created.append(await self.repo.create(holiday))
        return created
