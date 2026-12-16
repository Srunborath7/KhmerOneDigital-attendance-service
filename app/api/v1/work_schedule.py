from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.response import ApiResponse, success_response
from app.core.security import TokenPayload, get_current_token, require_permission
from app.domain.work_schedule.schema import (
    WorkScheduleCreateRequest,
    WorkScheduleResponse,
    WorkScheduleUpdateRequest,
)
from app.modules.organization import get_company_code
from app.repositories.work_schedule_repository import WorkScheduleRepository
from app.services.work_schedule_service import WorkScheduleService

router = APIRouter(prefix="/work-schedules", tags=["work-schedules"])


def get_work_schedule_service(
    db: AsyncSession = Depends(get_db),
) -> WorkScheduleService:
    return WorkScheduleService(WorkScheduleRepository(db))


@router.get("", response_model=ApiResponse[list[WorkScheduleResponse]], dependencies=[Depends(require_permission("work_schedule.read"))])
async def list_work_schedules(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    is_active: bool | None = Query(default=None),
    company_code: str | None = Depends(get_company_code),
    service: WorkScheduleService = Depends(get_work_schedule_service),
) -> ApiResponse[list[WorkScheduleResponse]]:
    schedules = await service.list_work_schedules(
        skip=skip,
        limit=limit,
        is_active=is_active,
        company_code=company_code,
    )
    return success_response(
        data=schedules,
        message="Work schedules retrieved successfully.",
    )


@router.get("/{work_schedule_id}", response_model=ApiResponse[WorkScheduleResponse], dependencies=[Depends(require_permission("work_schedule.read"))])
async def get_work_schedule(
    work_schedule_id: UUID,
    _: TokenPayload = Depends(get_current_token),
    service: WorkScheduleService = Depends(get_work_schedule_service),
) -> ApiResponse[WorkScheduleResponse]:
    schedule = await service.get_work_schedule(work_schedule_id)
    return success_response(
        data=schedule,
        message="Work schedule retrieved successfully.",
    )


@router.post("", response_model=ApiResponse[WorkScheduleResponse], status_code=status.HTTP_201_CREATED)
async def create_work_schedule(
    payload: WorkScheduleCreateRequest,
    token: TokenPayload = Depends(require_permission("work_schedule.create")),
    company_code: str | None = Depends(get_company_code),
    service: WorkScheduleService = Depends(get_work_schedule_service),
) -> ApiResponse[WorkScheduleResponse]:
    schedule = await service.create_work_schedule(
        payload,
        create_by=token.sub,
        company_code=company_code,
    )
    return success_response(
        data=schedule,
        message="Work schedule created successfully.",
    )


@router.patch("/{work_schedule_id}", response_model=ApiResponse[WorkScheduleResponse], dependencies=[Depends(require_permission("work_schedule.update"))])
async def update_work_schedule(
    work_schedule_id: UUID,
    payload: WorkScheduleUpdateRequest,
    service: WorkScheduleService = Depends(get_work_schedule_service),
) -> ApiResponse[WorkScheduleResponse]:
    schedule = await service.update_work_schedule(work_schedule_id, payload)
    return success_response(
        data=schedule,
        message="Work schedule updated successfully.",
    )


@router.delete("/{work_schedule_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_permission("work_schedule.delete"))])
async def delete_work_schedule(
    work_schedule_id: UUID,
    service: WorkScheduleService = Depends(get_work_schedule_service),
) -> None:
    await service.delete_work_schedule(work_schedule_id)
