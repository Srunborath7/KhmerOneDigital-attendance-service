from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.response import ApiResponse, success_response
from app.core.security import TokenPayload, get_current_token, require_permission
from app.domain.check_in_location.schema import (
    CheckInLocationCreateRequest,
    CheckInLocationResponse,
    CheckInLocationUpdateRequest,
)
from app.modules.organization import get_company_code
from app.repositories.check_in_location_repository import CheckInLocationRepository
from app.services.check_in_location_service import CheckInLocationService

router = APIRouter(prefix="/check-in-locations", tags=["check-in-locations"])


def get_check_in_location_service(
    db: AsyncSession = Depends(get_db),
) -> CheckInLocationService:
    return CheckInLocationService(CheckInLocationRepository(db))


@router.get("", response_model=ApiResponse[list[CheckInLocationResponse]], dependencies=[Depends(require_permission("check_in_location.read"))])
async def list_check_in_locations(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    branch_id: UUID | None = Query(default=None),
    department_id: UUID | None = Query(default=None),
    is_active: bool | None = Query(default=None),
    company_code: str | None = Depends(get_company_code),
    service: CheckInLocationService = Depends(get_check_in_location_service),
) -> ApiResponse[list[CheckInLocationResponse]]:
    locations = await service.list_locations(
        skip=skip,
        limit=limit,
        branch_id=branch_id,
        department_id=department_id,
        is_active=is_active,
        company_code=company_code,
    )
    return success_response(
        data=locations,
        message="Check-in locations retrieved successfully.",
    )


@router.get("/{location_id}", response_model=ApiResponse[CheckInLocationResponse], dependencies=[Depends(require_permission("check_in_location.read"))])
async def get_check_in_location(
    location_id: UUID,
    _: TokenPayload = Depends(get_current_token),
    service: CheckInLocationService = Depends(get_check_in_location_service),
) -> ApiResponse[CheckInLocationResponse]:
    location = await service.get_location(location_id)
    return success_response(
        data=location,
        message="Check-in location retrieved successfully.",
    )


@router.post("", response_model=ApiResponse[CheckInLocationResponse], status_code=status.HTTP_201_CREATED)
async def create_check_in_location(
    payload: CheckInLocationCreateRequest,
    token: TokenPayload = Depends(require_permission("check_in_location.create")),
    company_code: str | None = Depends(get_company_code),
    service: CheckInLocationService = Depends(get_check_in_location_service),
) -> ApiResponse[CheckInLocationResponse]:
    location = await service.create_location(
        payload,
        create_by=token.sub,
        company_code=company_code,
    )
    return success_response(
        data=location,
        message="Check-in location created successfully.",
    )


@router.patch("/{location_id}", response_model=ApiResponse[CheckInLocationResponse], dependencies=[Depends(require_permission("check_in_location.update"))])
async def update_check_in_location(
    location_id: UUID,
    payload: CheckInLocationUpdateRequest,
    service: CheckInLocationService = Depends(get_check_in_location_service),
) -> ApiResponse[CheckInLocationResponse]:
    location = await service.update_location(location_id, payload)
    return success_response(
        data=location,
        message="Check-in location updated successfully.",
    )


@router.delete("/{location_id}", response_model=ApiResponse[None], dependencies=[Depends(require_permission("check_in_location.delete"))])
async def delete_check_in_location(
    location_id: UUID,
    _: TokenPayload = Depends(get_current_token),
    service: CheckInLocationService = Depends(get_check_in_location_service),
) -> ApiResponse[None]:
    await service.delete_location(location_id)
    return success_response(
        data=None,
        message="Check-in location deleted successfully.",
    )
