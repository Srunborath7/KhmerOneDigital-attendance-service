from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.response import ApiResponse, success_response
from app.core.security import TokenPayload, get_current_token, require_permission
from app.domain.leave_request.schema import (
    LeaveRequestCreateRequest,
    LeaveRequestResponse,
    LeaveRequestReviewRequest,
    LeaveRequestUpdateRequest,
    LeaveTypeCreateRequest,
    LeaveTypeResponse,
    LeaveTypeUpdateRequest,
)
from app.modules.organization import get_company_code
from app.repositories.leave_request_repository import (
    LeaveRequestRepository,
    LeaveTypeRepository,
)
from app.services.leave_request_service import LeaveRequestService, LeaveTypeService

router = APIRouter(prefix="/leave-requests", tags=["leave-requests"])
type_router = APIRouter(prefix="/leave-types", tags=["leave-types"])


def get_leave_type_service(db: AsyncSession = Depends(get_db)) -> LeaveTypeService:
    return LeaveTypeService(LeaveTypeRepository(db))


def get_leave_request_service(db: AsyncSession = Depends(get_db)) -> LeaveRequestService:
    return LeaveRequestService(
        repo=LeaveRequestRepository(db),
        leave_type_repo=LeaveTypeRepository(db),
    )

@type_router.get("", response_model=ApiResponse[list[LeaveTypeResponse]], dependencies=[Depends(require_permission("leave_type.read"))])
async def list_leave_types(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    is_active: bool | None = Query(default=None),
    company_code: str | None = Depends(get_company_code),
    service: LeaveTypeService = Depends(get_leave_type_service),
) -> ApiResponse[list[LeaveTypeResponse]]:
    leave_types = await service.list_leave_types(
        skip=skip,
        limit=limit,
        is_active=is_active,
        company_code=company_code,
    )
    return success_response(
        data=leave_types,
        message="Leave types retrieved successfully.",
    )


@type_router.get("/{leave_type_id}", response_model=ApiResponse[LeaveTypeResponse], dependencies=[Depends(require_permission("leave_type.read"))])
async def get_leave_type(
    leave_type_id: UUID,
    _: TokenPayload = Depends(get_current_token),
    service: LeaveTypeService = Depends(get_leave_type_service),
) -> ApiResponse[LeaveTypeResponse]:
    leave_type = await service.get_leave_type(leave_type_id)
    return success_response(
        data=leave_type,
        message="Leave type retrieved successfully.",
    )


@type_router.post("", response_model=ApiResponse[LeaveTypeResponse], status_code=status.HTTP_201_CREATED)
async def create_leave_type(
    payload: LeaveTypeCreateRequest,
    token: TokenPayload = Depends(require_permission("leave_type.create")),
    company_code: str | None = Depends(get_company_code),
    service: LeaveTypeService = Depends(get_leave_type_service),
) -> ApiResponse[LeaveTypeResponse]:
    leave_type = await service.create_leave_type(
        payload,
        create_by=token.sub,
        company_code=company_code,
    )
    return success_response(
        data=leave_type,
        message="Leave type created successfully.",
    )


@type_router.patch("/{leave_type_id}", response_model=ApiResponse[LeaveTypeResponse], dependencies=[Depends(require_permission("leave_type.update"))])
async def update_leave_type(
    leave_type_id: UUID,
    payload: LeaveTypeUpdateRequest,
    service: LeaveTypeService = Depends(get_leave_type_service),
) -> ApiResponse[LeaveTypeResponse]:
    leave_type = await service.update_leave_type(leave_type_id, payload)
    return success_response(
        data=leave_type,
        message="Leave type updated successfully.",
    )


@type_router.delete("/{leave_type_id}", response_model=ApiResponse[None], dependencies=[Depends(require_permission("leave_type.delete"))])
async def delete_leave_type(
    leave_type_id: UUID,
    _: TokenPayload = Depends(get_current_token),
    service: LeaveTypeService = Depends(get_leave_type_service),
) -> ApiResponse[None]:
    await service.delete_leave_type(leave_type_id)
    return success_response(
        data=None,
        message="Leave type deleted successfully.",
    )


#Leave Requests
@router.get("", response_model=ApiResponse[list[LeaveRequestResponse]], dependencies=[Depends(require_permission("leave_request.read"))])
async def list_leave_requests(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    employee_id: UUID | None = Query(default=None),
    leave_type_id: UUID | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    branch_id: UUID | None = Query(default=None),
    department_id: UUID | None = Query(default=None),
    start_from: date | None = Query(default=None),
    end_to: date | None = Query(default=None),
    company_code: str | None = Depends(get_company_code),
    service: LeaveRequestService = Depends(get_leave_request_service),
) -> ApiResponse[list[LeaveRequestResponse]]:
    leave_requests = await service.list_leave_requests(
        skip=skip,
        limit=limit,
        employee_id=employee_id,
        leave_type_id=leave_type_id,
        status=status_filter,
        branch_id=branch_id,
        department_id=department_id,
        start_from=start_from,
        end_to=end_to,
        company_code=company_code,
    )
    return success_response(
        data=leave_requests,
        message="Leave requests retrieved successfully.",
    )


@router.get("/{leave_request_id}", response_model=ApiResponse[LeaveRequestResponse], dependencies=[Depends(require_permission("leave_request.read"))])
async def get_leave_request(
    leave_request_id: UUID,
    _: TokenPayload = Depends(get_current_token),
    service: LeaveRequestService = Depends(get_leave_request_service),
) -> ApiResponse[LeaveRequestResponse]:
    leave_request = await service.get_leave_request(leave_request_id)
    return success_response(
        data=leave_request,
        message="Leave request retrieved successfully.",
    )


@router.post("", response_model=ApiResponse[LeaveRequestResponse], status_code=status.HTTP_201_CREATED)
async def create_leave_request(
    payload: LeaveRequestCreateRequest,
    token: TokenPayload = Depends(require_permission("leave_request.create")),
    company_code: str | None = Depends(get_company_code),
    service: LeaveRequestService = Depends(get_leave_request_service),
) -> ApiResponse[LeaveRequestResponse]:
    leave_request = await service.create_leave_request(
        payload,
        create_by=token.sub,
        company_code=company_code,
    )
    return success_response(
        data=leave_request,
        message="Leave request submitted successfully.",
    )


@router.patch("/{leave_request_id}", response_model=ApiResponse[LeaveRequestResponse], dependencies=[Depends(require_permission("leave_request.update"))])
async def update_leave_request(
    leave_request_id: UUID,
    payload: LeaveRequestUpdateRequest,
    service: LeaveRequestService = Depends(get_leave_request_service),
) -> ApiResponse[LeaveRequestResponse]:
    leave_request = await service.update_leave_request(leave_request_id, payload)
    return success_response(
        data=leave_request,
        message="Leave request updated successfully.",
    )


@router.post("/{leave_request_id}/review", response_model=ApiResponse[LeaveRequestResponse])
async def review_leave_request(
    leave_request_id: UUID,
    payload: LeaveRequestReviewRequest,
    token: TokenPayload = Depends(require_permission("leave_request.review")),
    service: LeaveRequestService = Depends(get_leave_request_service),
) -> ApiResponse[LeaveRequestResponse]:
    leave_request = await service.review_leave_request(
        leave_request_id,
        payload,
        reviewer_id=token.sub,
    )
    return success_response(
        data=leave_request,
        message=f"Leave request {payload.status} successfully.",
    )


@router.post("/{leave_request_id}/cancel", response_model=ApiResponse[LeaveRequestResponse], dependencies=[Depends(require_permission("leave_request.update"))])
async def cancel_leave_request(
    leave_request_id: UUID,
    service: LeaveRequestService = Depends(get_leave_request_service),
) -> ApiResponse[LeaveRequestResponse]:
    leave_request = await service.cancel_leave_request(leave_request_id)
    return success_response(
        data=leave_request,
        message="Leave request cancelled successfully.",
    )


@router.delete("/{leave_request_id}", response_model=ApiResponse[None], dependencies=[Depends(require_permission("leave_request.delete"))])
async def delete_leave_request(
    leave_request_id: UUID,
    _: TokenPayload = Depends(get_current_token),
    service: LeaveRequestService = Depends(get_leave_request_service),
) -> ApiResponse[None]:
    await service.delete_leave_request(leave_request_id)
    return success_response(
        data=None,
        message="Leave request deleted successfully.",
    )
