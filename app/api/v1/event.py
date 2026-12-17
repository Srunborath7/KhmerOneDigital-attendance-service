from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.response import ApiResponse, success_response
from app.core.security import TokenPayload, get_current_token, require_permission
from app.domain.event.schema import (
    EventCreateRequest,
    EventResponse,
    EventTypeCreateRequest,
    EventTypeResponse,
    EventTypeUpdateRequest,
    EventUpdateRequest,
)
from app.modules.organization import get_company_code
from app.repositories.event_repository import EventRepository, EventTypeRepository
from app.services.event_service import EventService, EventTypeService

router = APIRouter(prefix="/events", tags=["events"])
type_router = APIRouter(prefix="/event-types", tags=["event-types"])


def get_event_service(db: AsyncSession = Depends(get_db)) -> EventService:
    return EventService(
        repo=EventRepository(db),
        event_type_repo=EventTypeRepository(db),
    )


def get_event_type_service(db: AsyncSession = Depends(get_db)) -> EventTypeService:
    return EventTypeService(EventTypeRepository(db))


# --- Event Types ---


@type_router.get(
    "",
    response_model=ApiResponse[list[EventTypeResponse]],
    dependencies=[Depends(require_permission("event_type.read"))],
)
async def list_event_types(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    is_active: bool | None = Query(default=None),
    company_code: str | None = Depends(get_company_code),
    service: EventTypeService = Depends(get_event_type_service),
) -> ApiResponse[list[EventTypeResponse]]:
    event_types = await service.list_event_types(
        skip=skip,
        limit=limit,
        is_active=is_active,
        company_code=company_code,
    )
    return success_response(
        data=event_types,
        message="Event types retrieved successfully.",
    )


@type_router.get(
    "/{event_type_id}",
    response_model=ApiResponse[EventTypeResponse],
    dependencies=[Depends(require_permission("event_type.read"))],
)
async def get_event_type(
    event_type_id: UUID,
    _: TokenPayload = Depends(get_current_token),
    service: EventTypeService = Depends(get_event_type_service),
) -> ApiResponse[EventTypeResponse]:
    event_type = await service.get_event_type(event_type_id)
    return success_response(
        data=event_type,
        message="Event type retrieved successfully.",
    )


@type_router.post(
    "",
    response_model=ApiResponse[EventTypeResponse],
    status_code=status.HTTP_201_CREATED,
)
async def create_event_type(
    payload: EventTypeCreateRequest,
    token: TokenPayload = Depends(require_permission("event_type.create")),
    company_code: str | None = Depends(get_company_code),
    service: EventTypeService = Depends(get_event_type_service),
) -> ApiResponse[EventTypeResponse]:
    event_type = await service.create_event_type(
        payload,
        create_by=token.sub,
        company_code=company_code,
    )
    return success_response(
        data=event_type,
        message="Event type created successfully.",
    )


@type_router.patch(
    "/{event_type_id}",
    response_model=ApiResponse[EventTypeResponse],
    dependencies=[Depends(require_permission("event_type.update"))],
)
async def update_event_type(
    event_type_id: UUID,
    payload: EventTypeUpdateRequest,
    service: EventTypeService = Depends(get_event_type_service),
) -> ApiResponse[EventTypeResponse]:
    event_type = await service.update_event_type(event_type_id, payload)
    return success_response(
        data=event_type,
        message="Event type updated successfully.",
    )


@type_router.delete(
    "/{event_type_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_permission("event_type.delete"))],
)
async def delete_event_type(
    event_type_id: UUID,
    service: EventTypeService = Depends(get_event_type_service),
) -> None:
    await service.delete_event_type(event_type_id)


# --- Events ---


@router.get(
    "",
    response_model=ApiResponse[list[EventResponse]],
    dependencies=[Depends(require_permission("event.read"))],
)
async def list_events(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    event_type_id: UUID | None = Query(default=None),
    branch_id: UUID | None = Query(default=None),
    department_id: UUID | None = Query(default=None),
    start_from: datetime | None = Query(default=None),
    end_to: datetime | None = Query(default=None),
    is_active: bool | None = Query(default=None),
    company_code: str | None = Depends(get_company_code),
    service: EventService = Depends(get_event_service),
) -> ApiResponse[list[EventResponse]]:
    events = await service.list_events(
        skip=skip,
        limit=limit,
        event_type_id=event_type_id,
        branch_id=branch_id,
        department_id=department_id,
        start_from=start_from,
        end_to=end_to,
        is_active=is_active,
        company_code=company_code,
    )
    return success_response(
        data=events,
        message="Events retrieved successfully.",
    )


@router.get(
    "/{event_id}",
    response_model=ApiResponse[EventResponse],
    dependencies=[Depends(require_permission("event.read"))],
)
async def get_event(
    event_id: UUID,
    _: TokenPayload = Depends(get_current_token),
    service: EventService = Depends(get_event_service),
) -> ApiResponse[EventResponse]:
    event = await service.get_event(event_id)
    return success_response(
        data=event,
        message="Event retrieved successfully.",
    )


@router.post(
    "",
    response_model=ApiResponse[EventResponse],
    status_code=status.HTTP_201_CREATED,
)
async def create_event(
    payload: EventCreateRequest,
    token: TokenPayload = Depends(require_permission("event.create")),
    company_code: str | None = Depends(get_company_code),
    service: EventService = Depends(get_event_service),
) -> ApiResponse[EventResponse]:
    event = await service.create_event(
        payload,
        create_by=token.sub,
        company_code=company_code,
    )
    return success_response(
        data=event,
        message="Event created successfully.",
    )


@router.patch(
    "/{event_id}",
    response_model=ApiResponse[EventResponse],
    dependencies=[Depends(require_permission("event.update"))],
)
async def update_event(
    event_id: UUID,
    payload: EventUpdateRequest,
    service: EventService = Depends(get_event_service),
) -> ApiResponse[EventResponse]:
    event = await service.update_event(event_id, payload)
    return success_response(
        data=event,
        message="Event updated successfully.",
    )


@router.delete(
    "/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_permission("event.delete"))],
)
async def delete_event(
    event_id: UUID,
    service: EventService = Depends(get_event_service),
) -> None:
    await service.delete_event(event_id)
