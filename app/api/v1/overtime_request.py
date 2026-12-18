from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.response import ApiResponse, success_response
from app.core.security import TokenPayload, get_current_token, require_permission
from app.domain.overtime_request.schema import (
    OvertimeRequestCreateRequest,
    OvertimeRequestResponse,
    OvertimeRequestReviewRequest,
    OvertimeRequestUpdateRequest,
)
from app.modules.organization import get_company_code
from app.repositories.overtime_request_repository import OverTimeRequestRepository
from app.services.overtime_request_service import OvertimeRequestService

router = APIRouter(prefix="/overtime-requests", tags=["overtime-requests"])


def get_overtime_request_service(
    db: AsyncSession = Depends(get_db),
) -> OvertimeRequestService:
    return OvertimeRequestService(OverTimeRequestRepository(db))


@router.get(
    "",
    response_model=ApiResponse[list[OvertimeRequestResponse]],
    dependencies=[Depends(require_permission("overtime_request.read"))],
)
async def list_overtime_requests(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    employee_id: UUID | None = Query(default=None),
    overtime_type: str | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    branch_id: UUID | None = Query(default=None),
    department_id: UUID | None = Query(default=None),
    start_from: date | None = Query(default=None),
    end_to: date | None = Query(default=None),
    company_code: str | None = Depends(get_company_code),
    service: OvertimeRequestService = Depends(get_overtime_request_service),
) -> ApiResponse[list[OvertimeRequestResponse]]:
    overtime_requests = await service.list_overtime_requests(
        skip=skip,
        limit=limit,
        employee_id=employee_id,
        overtime_type=overtime_type,
        status=status_filter,
        branch_id=branch_id,
        department_id=department_id,
        start_from=start_from,
        end_to=end_to,
        company_code=company_code,
    )
    return success_response(
        data=overtime_requests,
        message="Overtime requests retrieved successfully.",
    )


@router.get(
    "/{overtime_request_id}",
    response_model=ApiResponse[OvertimeRequestResponse],
    dependencies=[Depends(require_permission("overtime_request.read"))],
)
async def get_overtime_request(
    overtime_request_id: UUID,
    _: TokenPayload = Depends(get_current_token),
    service: OvertimeRequestService = Depends(get_overtime_request_service),
) -> ApiResponse[OvertimeRequestResponse]:
    overtime_request = await service.get_overtime_request(overtime_request_id)
    return success_response(
        data=overtime_request,
        message="Overtime request retrieved successfully.",
    )


@router.post(
    "",
    response_model=ApiResponse[OvertimeRequestResponse],
    status_code=status.HTTP_201_CREATED,
)
async def create_overtime_request(
    payload: OvertimeRequestCreateRequest,
    token: TokenPayload = Depends(require_permission("overtime_request.create")),
    company_code: str | None = Depends(get_company_code),
    service: OvertimeRequestService = Depends(get_overtime_request_service),
) -> ApiResponse[OvertimeRequestResponse]:
    overtime_request = await service.create_overtime_request(
        payload,
        create_by=token.sub,
        company_code=company_code,
    )
    return success_response(
        data=overtime_request,
        message="Overtime request submitted successfully.",
    )


@router.patch(
    "/{overtime_request_id}",
    response_model=ApiResponse[OvertimeRequestResponse],
    dependencies=[Depends(require_permission("overtime_request.update"))],
)
async def update_overtime_request(
    overtime_request_id: UUID,
    payload: OvertimeRequestUpdateRequest,
    service: OvertimeRequestService = Depends(get_overtime_request_service),
) -> ApiResponse[OvertimeRequestResponse]:
    overtime_request = await service.update_overtime_request(
        overtime_request_id, payload
    )
    return success_response(
        data=overtime_request,
        message="Overtime request updated successfully.",
    )


@router.post(
    "/{overtime_request_id}/review",
    response_model=ApiResponse[OvertimeRequestResponse],
)
async def review_overtime_request(
    overtime_request_id: UUID,
    payload: OvertimeRequestReviewRequest,
    token: TokenPayload = Depends(require_permission("overtime_request.review")),
    service: OvertimeRequestService = Depends(get_overtime_request_service),
) -> ApiResponse[OvertimeRequestResponse]:
    overtime_request = await service.review_overtime_request(
        overtime_request_id,
        payload,
        reviewer_id=token.sub,
    )
    return success_response(
        data=overtime_request,
        message=f"Overtime request {payload.status} successfully.",
    )


@router.post(
    "/{overtime_request_id}/cancel",
    response_model=ApiResponse[OvertimeRequestResponse],
    dependencies=[Depends(require_permission("overtime_request.update"))],
)
async def cancel_overtime_request(
    overtime_request_id: UUID,
    service: OvertimeRequestService = Depends(get_overtime_request_service),
) -> ApiResponse[OvertimeRequestResponse]:
    overtime_request = await service.cancel_overtime_request(overtime_request_id)
    return success_response(
        data=overtime_request,
        message="Overtime request cancelled successfully.",
    )


@router.delete(
    "/{overtime_request_id}",
    response_model=ApiResponse[None],
    dependencies=[Depends(require_permission("overtime_request.delete"))],
)
async def delete_overtime_request(
    overtime_request_id: UUID,
    _: TokenPayload = Depends(get_current_token),
    service: OvertimeRequestService = Depends(get_overtime_request_service),
) -> ApiResponse[None]:
    await service.delete_overtime_request(overtime_request_id)
    return success_response(
        data=None,
        message="Overtime request deleted successfully.",
    )
