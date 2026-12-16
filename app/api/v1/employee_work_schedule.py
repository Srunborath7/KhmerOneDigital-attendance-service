from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.response import ApiResponse, success_response
from app.core.security import TokenPayload, get_current_token, require_permission
from app.domain.employee_work_schedule.schema import (
    EmployeeWorkScheduleCreateRequest,
    EmployeeWorkScheduleResponse,
    EmployeeWorkScheduleUpdateRequest,
)
from app.modules.organization import get_company_code
from app.repositories.employee_work_schedule_repository import (
    EmployeeWorkScheduleRepository,
)
from app.repositories.work_schedule_repository import WorkScheduleRepository
from app.services.employee_work_schedule_service import EmployeeWorkScheduleService

router = APIRouter(
    prefix="/employee-work-schedules",
    tags=["employee-work-schedules"],
)


def get_employee_work_schedule_service(
    db: AsyncSession = Depends(get_db),
) -> EmployeeWorkScheduleService:
    return EmployeeWorkScheduleService(
        repo=EmployeeWorkScheduleRepository(db),
        work_schedule_repo=WorkScheduleRepository(db),
    )


@router.get("", response_model=ApiResponse[list[EmployeeWorkScheduleResponse]], dependencies=[Depends(require_permission("employee_work_schedule.read"))])
async def list_employee_work_schedules(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    employee_id: UUID | None = Query(default=None),
    work_schedule_id: UUID | None = Query(default=None),
    is_active: bool | None = Query(default=None),
    company_code: str | None = Depends(get_company_code),
    service: EmployeeWorkScheduleService = Depends(get_employee_work_schedule_service),
) -> ApiResponse[list[EmployeeWorkScheduleResponse]]:
    assignments = await service.list_assignments(
        skip=skip,
        limit=limit,
        employee_id=employee_id,
        work_schedule_id=work_schedule_id,
        is_active=is_active,
        company_code=company_code,
    )
    return success_response(
        data=assignments,
        message="Employee work schedules retrieved successfully.",
    )


@router.get("/active", response_model=ApiResponse[EmployeeWorkScheduleResponse], dependencies=[Depends(require_permission("employee_work_schedule.read"))])
async def get_active_employee_work_schedule(
    employee_id: UUID = Query(...),
    target_date: date | None = Query(default=None),
    company_code: str | None = Depends(get_company_code),
    service: EmployeeWorkScheduleService = Depends(get_employee_work_schedule_service),
) -> ApiResponse[EmployeeWorkScheduleResponse]:
    assignment = await service.get_active_for_employee(
        employee_id=employee_id,
        target_date=target_date,
        company_code=company_code,
    )
    return success_response(
        data=assignment,
        message="Active employee work schedule retrieved successfully.",
    )


@router.get("/{assignment_id}", response_model=ApiResponse[EmployeeWorkScheduleResponse], dependencies=[Depends(require_permission("employee_work_schedule.read"))])
async def get_employee_work_schedule(
    assignment_id: UUID,
    _: TokenPayload = Depends(get_current_token),
    service: EmployeeWorkScheduleService = Depends(get_employee_work_schedule_service),
) -> ApiResponse[EmployeeWorkScheduleResponse]:
    assignment = await service.get_assignment(assignment_id)
    return success_response(
        data=assignment,
        message="Employee work schedule retrieved successfully.",
    )


@router.post("", response_model=ApiResponse[EmployeeWorkScheduleResponse], status_code=status.HTTP_201_CREATED)
async def create_employee_work_schedule(
    payload: EmployeeWorkScheduleCreateRequest,
    token: TokenPayload = Depends(require_permission("employee_work_schedule.create")),
    company_code: str | None = Depends(get_company_code),
    service: EmployeeWorkScheduleService = Depends(get_employee_work_schedule_service),
) -> ApiResponse[EmployeeWorkScheduleResponse]:
    assignment = await service.create_assignment(
        payload,
        create_by=token.sub,
        company_code=company_code,
    )
    return success_response(
        data=assignment,
        message="Employee work schedule assigned successfully.",
    )


@router.patch("/{assignment_id}",response_model=ApiResponse[EmployeeWorkScheduleResponse], dependencies=[Depends(require_permission("employee_work_schedule.update"))])
async def update_employee_work_schedule(
    assignment_id: UUID,
    payload: EmployeeWorkScheduleUpdateRequest,
    service: EmployeeWorkScheduleService = Depends(get_employee_work_schedule_service),
) -> ApiResponse[EmployeeWorkScheduleResponse]:
    assignment = await service.update_assignment(assignment_id, payload)
    return success_response(
        data=assignment,
        message="Employee work schedule updated successfully.",
    )


@router.delete("/{assignment_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_permission("employee_work_schedule.delete"))])
async def delete_employee_work_schedule(
    assignment_id: UUID,
    service: EmployeeWorkScheduleService = Depends(get_employee_work_schedule_service),
) -> None:
    await service.delete_assignment(assignment_id)
