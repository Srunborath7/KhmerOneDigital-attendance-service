from uuid import UUID

from app.core.exception import ConflictException, NotFoundException
from app.domain.check_in_location.model import CheckInLocation
from app.domain.check_in_location.schema import (
    CheckInLocationCreateRequest,
    CheckInLocationUpdateRequest,
)
from app.repositories.check_in_location_repository import CheckInLocationRepository
from app.services.base.base_service import BaseService


class CheckInLocationService(
    BaseService[CheckInLocation, CheckInLocationRepository]
):
    """Business logic for CheckInLocation management."""

    def __init__(self, repo: CheckInLocationRepository) -> None:
        super().__init__(repo, entity_name="CheckInLocation")

    async def get_location(self, location_id: UUID) -> CheckInLocation:
        location = await self.repo.get_active_by_id(location_id)
        if location is None:
            raise NotFoundException("Check-in location not found.")
        return location

    async def list_locations(
        self,
        skip: int = 0,
        limit: int = 100,
        branch_id: UUID | None = None,
        department_id: UUID | None = None,
        is_active: bool | None = None,
        company_code: str | None = None,
    ) -> list[CheckInLocation]:
        return await self.repo.list_active(
            skip=skip,
            limit=limit,
            branch_id=branch_id,
            department_id=department_id,
            is_active=is_active,
            company_code=company_code,
        )

    async def create_location(
        self,
        payload: CheckInLocationCreateRequest,
        create_by: UUID,
        company_code: str | None = None,
    ) -> CheckInLocation:
        name = payload.name.strip()
        existing = await self.repo.get_by_name(name, company_code=company_code)
        if existing is not None:
            raise ConflictException("Check-in location name already exists.")

        if payload.is_default:
            await self.repo.clear_default(company_code=company_code)

        data = payload.model_dump()
        data["name"] = name
        if data.get("address") is not None:
            data["address"] = data["address"].strip() or None
        if data.get("description") is not None:
            data["description"] = data["description"].strip() or None
        data["create_by"] = create_by
        data["company_code"] = company_code

        location = CheckInLocation(**data)
        return await self.repo.create(location)

    async def update_location(
        self,
        location_id: UUID,
        payload: CheckInLocationUpdateRequest,
    ) -> CheckInLocation:
        location = await self.get_location(location_id)
        data = payload.model_dump(exclude_unset=True)

        if "name" in data and data["name"] is not None:
            data["name"] = data["name"].strip()
            existing = await self.repo.get_by_name(
                data["name"],
                company_code=location.company_code,
                exclude_id=location.id,
            )
            if existing is not None:
                raise ConflictException("Check-in location name already exists.")

        if data.get("is_default"):
            await self.repo.clear_default(
                company_code=location.company_code,
                exclude_id=location.id,
            )

        if "address" in data and data["address"] is not None:
            data["address"] = data["address"].strip() or None
        if "description" in data and data["description"] is not None:
            data["description"] = data["description"].strip() or None

        return await self.repo.update(location, data)

    async def delete_location(self, location_id: UUID) -> None:
        location = await self.get_location(location_id)
        await self.repo.soft_delete(location)
