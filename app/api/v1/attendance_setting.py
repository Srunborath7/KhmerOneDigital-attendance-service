from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.response import ApiResponse, success_response
from app.core.security import TokenPayload, get_current_token, require_permission
from app.domain.setting.schema import (
    AttendanceSettingCreateRequest,
    AttendanceSettingResponse,
    AttendanceSettingUpdateRequest,
)
from app.modules.organization import get_company_code
from app.repositories.attendance_setting_repository import AttendanceSettingRepository
from app.repositories.work_schedule_repository import WorkScheduleRepository
from app.services.attendance_setting_service import AttendanceSettingService

router = APIRouter(prefix="/attendance-settings", tags=["attendance-settings"])


def get_attendance_setting_service(
    db: AsyncSession = Depends(get_db),
) -> AttendanceSettingService:
    return AttendanceSettingService(
        repo=AttendanceSettingRepository(db),
        work_schedule_repo=WorkScheduleRepository(db),
    )


@router.get("", response_model=ApiResponse[list[AttendanceSettingResponse]], dependencies=[Depends(require_permission("attendance_setting.read"))])
async def list_attendance_settings(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    branch_id: UUID | None = Query(default=None),
    is_active: bool | None = Query(default=None),
    company_code: str | None = Depends(get_company_code),
    service: AttendanceSettingService = Depends(get_attendance_setting_service),
) -> ApiResponse[list[AttendanceSettingResponse]]:
    settings = await service.list_settings(
        skip=skip,
        limit=limit,
        branch_id=branch_id,
        is_active=is_active,
        company_code=company_code,
    )
    return success_response(
        data=settings,
        message="Attendance settings retrieved successfully.",
    )


@router.get("/effective", response_model=ApiResponse[AttendanceSettingResponse], dependencies=[Depends(require_permission("attendance_setting.read"))])
async def get_effective_attendance_setting(
    branch_id: UUID | None = Query(default=None),
    company_code: str | None = Depends(get_company_code),
    service: AttendanceSettingService = Depends(get_attendance_setting_service),
) -> ApiResponse[AttendanceSettingResponse]:
    setting = await service.get_effective_setting(
        company_code=company_code,
        branch_id=branch_id,
    )
    return success_response(
        data=setting,
        message="Effective attendance setting retrieved successfully.",
    )


@router.get("/{setting_id}", response_model=ApiResponse[AttendanceSettingResponse], dependencies=[Depends(require_permission("attendance_setting.read"))])
async def get_attendance_setting(
    setting_id: UUID,
    _: TokenPayload = Depends(get_current_token),
    service: AttendanceSettingService = Depends(get_attendance_setting_service),
) -> ApiResponse[AttendanceSettingResponse]:
    setting = await service.get_setting(setting_id)
    return success_response(
        data=setting,
        message="Attendance setting retrieved successfully.",
    )


@router.post("", response_model=ApiResponse[AttendanceSettingResponse], status_code=status.HTTP_201_CREATED)
async def create_attendance_setting(
    payload: AttendanceSettingCreateRequest,
    token: TokenPayload = Depends(require_permission("attendance_setting.create")),
    company_code: str | None = Depends(get_company_code),
    service: AttendanceSettingService = Depends(get_attendance_setting_service),
) -> ApiResponse[AttendanceSettingResponse]:
    setting = await service.create_setting(
        payload,
        create_by=token.sub,
        company_code=company_code,
    )
    return success_response(
        data=setting,
        message="Attendance setting created successfully.",
    )


@router.patch("/{setting_id}", response_model=ApiResponse[AttendanceSettingResponse], dependencies=[Depends(require_permission("attendance_setting.update"))])
async def update_attendance_setting(
    setting_id: UUID,
    payload: AttendanceSettingUpdateRequest,
    service: AttendanceSettingService = Depends(get_attendance_setting_service),
) -> ApiResponse[AttendanceSettingResponse]:
    setting = await service.update_setting(setting_id, payload)
    return success_response(
        data=setting,
        message="Attendance setting updated successfully.",
    )


@router.delete("/{setting_id}", response_model=ApiResponse[None], dependencies=[Depends(require_permission("attendance_setting.delete"))])
async def delete_attendance_setting(
    setting_id: UUID,
    _: TokenPayload = Depends(get_current_token),
    service: AttendanceSettingService = Depends(get_attendance_setting_service),
) -> ApiResponse[None]:
    await service.delete_setting(setting_id)
    return success_response(
        data=None,
        message="Attendance setting deleted successfully.",
    )
