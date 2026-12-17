from datetime import datetime
from uuid import UUID

from app.core.exception import BadRequestException, ConflictException, NotFoundException
from app.domain.event.model import Event, EventType
from app.domain.event.schema import (
    EventCreateRequest,
    EventTypeCreateRequest,
    EventTypeUpdateRequest,
    EventUpdateRequest,
)
from app.repositories.event_repository import EventRepository, EventTypeRepository
from app.services.base.base_service import BaseService


class EventTypeService(BaseService[EventType, EventTypeRepository]):
    """Business logic for EventType management."""

    def __init__(self, repo: EventTypeRepository) -> None:
        super().__init__(repo, entity_name="EventType")

    async def get_event_type(self, event_type_id: UUID) -> EventType:
        event_type = await self.repo.get_active_by_id(event_type_id)
        if event_type is None:
            raise NotFoundException("Event type not found.")
        return event_type

    async def list_event_types(
        self,
        skip: int = 0,
        limit: int = 100,
        is_active: bool | None = None,
        company_code: str | None = None,
    ) -> list[EventType]:
        return await self.repo.list_active(
            skip=skip,
            limit=limit,
            is_active=is_active,
            company_code=company_code,
        )

    async def create_event_type(
        self,
        payload: EventTypeCreateRequest,
        create_by: UUID,
        company_code: str | None = None,
    ) -> EventType:
        name = payload.name.strip()
        existing = await self.repo.get_by_name(name, company_code=company_code)
        if existing is not None:
            raise ConflictException("Event type name already exists.")

        data = payload.model_dump()
        data["name"] = name
        data["create_by"] = create_by
        data["company_code"] = company_code
        event_type = EventType(**data)
        return await self.repo.create(event_type)

    async def update_event_type(
        self,
        event_type_id: UUID,
        payload: EventTypeUpdateRequest,
    ) -> EventType:
        event_type = await self.get_event_type(event_type_id)
        data = payload.model_dump(exclude_unset=True)

        if "name" in data and data["name"] is not None:
            data["name"] = data["name"].strip()
            existing = await self.repo.get_by_name(
                data["name"],
                company_code=event_type.company_code,
                exclude_id=event_type.id,
            )
            if existing is not None:
                raise ConflictException("Event type name already exists.")

        return await self.repo.update(event_type, data)

    async def delete_event_type(self, event_type_id: UUID) -> None:
        event_type = await self.get_event_type(event_type_id)
        await self.repo.soft_delete(event_type)


class EventService(BaseService[Event, EventRepository]):
    """Business logic for Event management."""

    def __init__(
        self,
        repo: EventRepository,
        event_type_repo: EventTypeRepository | None = None,
    ) -> None:
        super().__init__(repo, entity_name="Event")
        self.event_type_repo = event_type_repo

    async def get_event(self, event_id: UUID) -> Event:
        event = await self.repo.get_active_by_id(event_id)
        if event is None:
            raise NotFoundException("Event not found.")
        return event

    async def list_events(
        self,
        skip: int = 0,
        limit: int = 100,
        event_type_id: UUID | None = None,
        branch_id: UUID | None = None,
        department_id: UUID | None = None,
        start_from: datetime | None = None,
        end_to: datetime | None = None,
        is_active: bool | None = None,
        company_code: str | None = None,
    ) -> list[Event]:
        return await self.repo.list_active(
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

    async def create_event(
        self,
        payload: EventCreateRequest,
        create_by: UUID,
        company_code: str | None = None,
    ) -> Event:
        if payload.event_type_id is not None and self.event_type_repo is not None:
            event_type = await self.event_type_repo.get_active_by_id(
                payload.event_type_id
            )
            if event_type is None:
                raise NotFoundException("Event type not found.")

        data = payload.model_dump()
        data["title"] = payload.title.strip()
        data["create_by"] = create_by
        data["company_code"] = company_code
        event = Event(**data)
        return await self.repo.create(event)

    async def update_event(
        self,
        event_id: UUID,
        payload: EventUpdateRequest,
    ) -> Event:
        event = await self.get_event(event_id)
        data = payload.model_dump(exclude_unset=True)

        if "title" in data and data["title"] is not None:
            data["title"] = data["title"].strip()

        if (
            "event_type_id" in data
            and data["event_type_id"] is not None
            and self.event_type_repo is not None
        ):
            event_type = await self.event_type_repo.get_active_by_id(
                data["event_type_id"]
            )
            if event_type is None:
                raise NotFoundException("Event type not found.")

        next_start = data.get("start_at", event.start_at)
        next_end = data.get("end_at", event.end_at)
        if next_end < next_start:
            raise BadRequestException("end_at must be on or after start_at.")

        return await self.repo.update(event, data)

    async def delete_event(self, event_id: UUID) -> None:
        event = await self.get_event(event_id)
        await self.repo.soft_delete(event)
