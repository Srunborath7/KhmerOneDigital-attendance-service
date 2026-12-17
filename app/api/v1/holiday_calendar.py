from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.enum import HolidayType
from app.core.response import ApiResponse, success_response
from app.core.security import TokenPayload, get_current_token, require_permission
from app.domain.holiday_calendar.schema import (
    HolidayCalendarCreateRequest,
    HolidayCalendarResponse,
    HolidayCalendarUpdateRequest,
    HolidayPresetItem,
)
from app.modules.organization import get_company_code
from app.repositories.holiday_calendar_repository import HolidayCalendarRepository
from app.services.holiday_calendar_service import HolidayCalendarService

router = APIRouter(prefix="/holiday-calendars", tags=["holiday-calendars"])


def get_holiday_calendar_service(
    db: AsyncSession = Depends(get_db),
) -> HolidayCalendarService:
    return HolidayCalendarService(HolidayCalendarRepository(db))


@router.get(
    "",
    response_model=ApiResponse[list[HolidayCalendarResponse]],
    dependencies=[Depends(require_permission("holiday_calendar.read"))],
)
async def list_holidays(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    holiday_type: HolidayType | None = Query(default=None),
    date_from: date | None = Query(default=None),
    date_to: date | None = Query(default=None),
    branch_id: UUID | None = Query(default=None),
    is_active: bool | None = Query(default=None),
    company_code: str | None = Depends(get_company_code),
    service: HolidayCalendarService = Depends(get_holiday_calendar_service),
) -> ApiResponse[list[HolidayCalendarResponse]]:
    holidays = await service.list_holidays(
        skip=skip,
        limit=limit,
        holiday_type=holiday_type,
        date_from=date_from,
        date_to=date_to,
        branch_id=branch_id,
        is_active=is_active,
        company_code=company_code,
    )
    return success_response(
        data=holidays,
        message="Holiday calendars retrieved successfully.",
    )


@router.get(
    "/khmer-presets",
    response_model=ApiResponse[list[HolidayPresetItem]],
    dependencies=[Depends(require_permission("holiday_calendar.read"))],
)
async def list_khmer_holiday_presets(
    year: int = Query(default=2026, ge=2000, le=2100),
    service: HolidayCalendarService = Depends(get_holiday_calendar_service),
) -> ApiResponse[list[HolidayPresetItem]]:
    presets = await service.get_khmer_presets(year)
    return success_response(
        data=presets,
        message=f"Khmer holiday presets for {year} retrieved successfully.",
    )


@router.post(
    "/import-khmer",
    response_model=ApiResponse[list[HolidayCalendarResponse]],
    status_code=status.HTTP_201_CREATED,
)
async def import_khmer_holidays(
    year: int = Query(default=2026, ge=2000, le=2100),
    token: TokenPayload = Depends(require_permission("holiday_calendar.create")),
    company_code: str | None = Depends(get_company_code),
    service: HolidayCalendarService = Depends(get_holiday_calendar_service),
) -> ApiResponse[list[HolidayCalendarResponse]]:
    created = await service.import_khmer_holidays(
        year=year,
        create_by=token.sub,
        company_code=company_code,
    )
    return success_response(
        data=created,
        message=f"Imported {len(created)} Khmer holidays for {year}.",
    )


@router.get(
    "/check",
    response_model=ApiResponse[HolidayCalendarResponse | None],
    dependencies=[Depends(require_permission("holiday_calendar.read"))],
)
async def check_holiday_for_date(
    target_date: date = Query(...),
    branch_id: UUID | None = Query(default=None),
    company_code: str | None = Depends(get_company_code),
    service: HolidayCalendarService = Depends(get_holiday_calendar_service),
) -> ApiResponse[HolidayCalendarResponse | None]:
    holiday = await service.get_holiday_for_date(
        target_date=target_date,
        company_code=company_code,
        branch_id=branch_id,
    )
    return success_response(
        data=holiday,
        message="Holiday found." if holiday else "No holiday on this date.",
    )


@router.get(
    "/{holiday_id}",
    response_model=ApiResponse[HolidayCalendarResponse],
    dependencies=[Depends(require_permission("holiday_calendar.read"))],
)
async def get_holiday(
    holiday_id: UUID,
    _: TokenPayload = Depends(get_current_token),
    service: HolidayCalendarService = Depends(get_holiday_calendar_service),
) -> ApiResponse[HolidayCalendarResponse]:
    holiday = await service.get_holiday(holiday_id)
    return success_response(
        data=holiday,
        message="Holiday calendar retrieved successfully.",
    )


@router.post(
    "",
    response_model=ApiResponse[HolidayCalendarResponse],
    status_code=status.HTTP_201_CREATED,
)
async def create_holiday(
    payload: HolidayCalendarCreateRequest,
    token: TokenPayload = Depends(require_permission("holiday_calendar.create")),
    company_code: str | None = Depends(get_company_code),
    service: HolidayCalendarService = Depends(get_holiday_calendar_service),
) -> ApiResponse[HolidayCalendarResponse]:
    holiday = await service.create_holiday(
        payload,
        create_by=token.sub,
        company_code=company_code,
    )
    return success_response(
        data=holiday,
        message="Holiday calendar created successfully.",
    )


@router.patch(
    "/{holiday_id}",
    response_model=ApiResponse[HolidayCalendarResponse],
    dependencies=[Depends(require_permission("holiday_calendar.update"))],
)
async def update_holiday(
    holiday_id: UUID,
    payload: HolidayCalendarUpdateRequest,
    service: HolidayCalendarService = Depends(get_holiday_calendar_service),
) -> ApiResponse[HolidayCalendarResponse]:
    holiday = await service.update_holiday(holiday_id, payload)
    return success_response(
        data=holiday,
        message="Holiday calendar updated successfully.",
    )


@router.delete(
    "/{holiday_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_permission("holiday_calendar.delete"))],
)
async def delete_holiday(
    holiday_id: UUID,
    service: HolidayCalendarService = Depends(get_holiday_calendar_service),
) -> None:
    await service.delete_holiday(holiday_id)
