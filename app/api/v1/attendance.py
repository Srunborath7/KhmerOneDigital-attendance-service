from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.enum import AttendanceStatus
from app.core.response import ApiResponse, success_response
from app.core.security import (
    TokenPayload,
    bearer_scheme,
    get_current_token,
    require_permission,
)
from app.domain.attendance.schema import (
    AttendanceCheckInRequest,
    AttendanceCheckOutRequest,
    AttendanceCreateRequest,
    AttendanceResponse,
    AttendanceUpdateRequest,
    MyAttendanceCheckInRequest,
    MyAttendanceCheckOutRequest,
)
from app.modules.core_client import CoreServiceClient
from app.modules.organization import get_company_code
from app.repositories.attendance_repository import AttendanceRepository
from app.repositories.employee_work_schedule_repository import (
    EmployeeWorkScheduleRepository,
)
from app.repositories.holiday_calendar_repository import HolidayCalendarRepository
from app.repositories.work_schedule_repository import WorkScheduleRepository
from app.services.attendance_service import AttendanceService

router = APIRouter(prefix="/attendances", tags=["Attendances"])


def get_attendance_service(
    db: AsyncSession = Depends(get_db),
) -> AttendanceService:
    return AttendanceService(
        repo=AttendanceRepository(db),
        employee_schedule_repo=EmployeeWorkScheduleRepository(db),
        work_schedule_repo=WorkScheduleRepository(db),
        holiday_repo=HolidayCalendarRepository(db),
    )


@router.get("", response_model=ApiResponse[list[AttendanceResponse]], dependencies=[Depends(require_permission("attendances.read"))])
async def list_attendances(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    employee_id: UUID | None = Query(default=None),
    status_filter: AttendanceStatus | None = Query(default=None, alias="status"),
    date_from: date | None = Query(default=None),
    date_to: date | None = Query(default=None),
    is_active: bool | None = Query(default=None),
    company_code: str | None = Depends(get_company_code),
    service: AttendanceService = Depends(get_attendance_service),
) -> ApiResponse[list[AttendanceResponse]]:
    attendances = await service.list_attendances(
        skip=skip,
        limit=limit,
        employee_id=employee_id,
        status=status_filter,
        date_from=date_from,
        date_to=date_to,
        is_active=is_active,
        company_code=company_code,
    )
    return success_response(
        data=attendances,
        message="Attendances retrieved successfully.",
    )


@router.post("/check-in", response_model=ApiResponse[AttendanceResponse], status_code=status.HTTP_201_CREATED)
async def check_in_attendance(
    payload: AttendanceCheckInRequest,
    token: TokenPayload = Depends(require_permission("attendances.create")),
    company_code: str | None = Depends(get_company_code),
    service: AttendanceService = Depends(get_attendance_service),
) -> ApiResponse[AttendanceResponse]:
    attendance = await service.check_in(
        payload,
        create_by=token.sub,
        company_code=company_code,
    )
    return success_response(
        data=attendance,
        message="Checked in successfully.",
    )


@router.post("/check-out", response_model=ApiResponse[AttendanceResponse], dependencies=[Depends(require_permission("attendances.update"))])
async def check_out_attendance(
    payload: AttendanceCheckOutRequest,
    company_code: str | None = Depends(get_company_code),
    service: AttendanceService = Depends(get_attendance_service),
) -> ApiResponse[AttendanceResponse]:
    attendance = await service.check_out(
        payload,
        company_code=company_code,
    )
    return success_response(
        data=attendance,
        message="Checked out successfully.",
    )


@router.get(
    "/me",
    response_model=ApiResponse[list[AttendanceResponse]],
)
async def list_my_attendances(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    status_filter: AttendanceStatus | None = Query(default=None, alias="status"),
    date_from: date | None = Query(default=None),
    date_to: date | None = Query(default=None),
    _: TokenPayload = Depends(get_current_token),
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    company_code: str | None = Depends(get_company_code),
    service: AttendanceService = Depends(get_attendance_service),
) -> ApiResponse[list[AttendanceResponse]]:
    employee_id = await CoreServiceClient().get_my_employee_id(credentials.credentials)
    attendances = await service.list_attendances(
        skip=skip,
        limit=limit,
        employee_id=employee_id,
        status=status_filter,
        date_from=date_from,
        date_to=date_to,
        company_code=company_code,
    )
    return success_response(
        data=attendances,
        message="My attendances retrieved successfully.",
    )


@router.post(
    "/me/check-in",
    response_model=ApiResponse[AttendanceResponse],
    status_code=status.HTTP_201_CREATED,
)
async def my_check_in(
    payload: MyAttendanceCheckInRequest,
    token: TokenPayload = Depends(get_current_token),
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    company_code: str | None = Depends(get_company_code),
    service: AttendanceService = Depends(get_attendance_service),
) -> ApiResponse[AttendanceResponse]:
    employee_id = await CoreServiceClient().get_my_employee_id(credentials.credentials)
    attendance = await service.check_in(
        AttendanceCheckInRequest(
            employee_id=employee_id,
            **payload.model_dump(),
        ),
        create_by=token.sub,
        company_code=company_code,
    )
    return success_response(
        data=attendance,
        message="Checked in successfully.",
    )


@router.post(
    "/me/check-out",
    response_model=ApiResponse[AttendanceResponse],
)
async def my_check_out(
    payload: MyAttendanceCheckOutRequest,
    _: TokenPayload = Depends(get_current_token),
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    company_code: str | None = Depends(get_company_code),
    service: AttendanceService = Depends(get_attendance_service),
) -> ApiResponse[AttendanceResponse]:
    employee_id = await CoreServiceClient().get_my_employee_id(credentials.credentials)
    attendance = await service.check_out(
        AttendanceCheckOutRequest(
            employee_id=employee_id,
            **payload.model_dump(),
        ),
        company_code=company_code,
    )
    return success_response(
        data=attendance,
        message="Checked out successfully.",
    )


@router.get("/{attendance_id}", response_model=ApiResponse[AttendanceResponse], dependencies=[Depends(require_permission("attendances.read"))])
async def get_attendance(
    attendance_id: UUID,
    _: TokenPayload = Depends(get_current_token),
    service: AttendanceService = Depends(get_attendance_service),
) -> ApiResponse[AttendanceResponse]:
    attendance = await service.get_attendance(attendance_id)
    return success_response(
        data=attendance,
        message="Attendance retrieved successfully.",
    )


@router.post("", response_model=ApiResponse[AttendanceResponse], status_code=status.HTTP_201_CREATED)
async def create_attendance(
    payload: AttendanceCreateRequest,
    token: TokenPayload = Depends(require_permission("attendances.create")),
    company_code: str | None = Depends(get_company_code),
    service: AttendanceService = Depends(get_attendance_service),
) -> ApiResponse[AttendanceResponse]:
    attendance = await service.create_attendance(
        payload,
        create_by=token.sub,
        company_code=company_code,
    )
    return success_response(
        data=attendance,
        message="Attendance created successfully.",
    )


@router.patch("/{attendance_id}", response_model=ApiResponse[AttendanceResponse], dependencies=[Depends(require_permission("attendances.update"))])
async def update_attendance(
    attendance_id: UUID,
    payload: AttendanceUpdateRequest,
    service: AttendanceService = Depends(get_attendance_service),
) -> ApiResponse[AttendanceResponse]:
    attendance = await service.update_attendance(attendance_id, payload)
    return success_response(
        data=attendance,
        message="Attendance updated successfully.",
    )


@router.delete("/{attendance_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_permission("attendances.delete"))])
async def delete_attendance(
    attendance_id: UUID,
    service: AttendanceService = Depends(get_attendance_service),
) -> None:
    await service.delete_attendance(attendance_id)

