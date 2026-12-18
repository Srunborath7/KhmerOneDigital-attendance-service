from datetime import date, datetime, time, timezone
from decimal import Decimal, ROUND_HALF_UP
from uuid import UUID

from app.core.exception import (
    BadRequestException,
    ConflictException,
    NotFoundException,
)
from app.domain.overtime_request.model import OvertimeRequest
from app.domain.overtime_request.schema import (
    OvertimeRequestCreateRequest,
    OvertimeRequestReviewRequest,
    OvertimeRequestUpdateRequest,
)
from app.repositories.overtime_request_repository import OverTimeRequestRepository
from app.services.base.base_service import BaseService

DEFAULT_MULTIPLIERS: dict[str, Decimal] = {
    "weekday": Decimal("1.50"),
    "weekend": Decimal("2.00"),
    "holiday": Decimal("3.00"),
}


class OvertimeRequestService(
    BaseService[OvertimeRequest, OverTimeRequestRepository]
):
    """Business logic for OvertimeRequest management."""

    def __init__(self, repo: OverTimeRequestRepository) -> None:
        super().__init__(repo, entity_name="OvertimeRequest")

    @staticmethod
    def _compute_total_hours(start_time: time, end_time: time) -> Decimal:
        start_minutes = start_time.hour * 60 + start_time.minute + start_time.second / 60
        end_minutes = end_time.hour * 60 + end_time.minute + end_time.second / 60
        hours = Decimal(str((end_minutes - start_minutes) / 60))
        return hours.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    async def get_overtime_request(
        self, overtime_request_id: UUID
    ) -> OvertimeRequest:
        overtime_request = await self.repo.get_active_by_id(overtime_request_id)
        if overtime_request is None:
            raise NotFoundException("Overtime request not found.")
        return overtime_request

    async def list_overtime_requests(
        self,
        skip: int = 0,
        limit: int = 100,
        employee_id: UUID | None = None,
        overtime_type: str | None = None,
        status: str | None = None,
        branch_id: UUID | None = None,
        department_id: UUID | None = None,
        start_from: date | None = None,
        end_to: date | None = None,
        company_code: str | None = None,
    ) -> list[OvertimeRequest]:
        return await self.repo.list_active(
            skip=skip,
            limit=limit,
            employee_id=employee_id,
            overtime_type=overtime_type,
            status=status,
            branch_id=branch_id,
            department_id=department_id,
            start_from=start_from,
            end_to=end_to,
            company_code=company_code,
        )

    async def create_overtime_request(
        self,
        payload: OvertimeRequestCreateRequest,
        create_by: UUID,
        company_code: str | None = None,
    ) -> OvertimeRequest:
        overlapping = await self.repo.get_overlapping(
            employee_id=payload.employee_id,
            overtime_date=payload.overtime_date,
            start_time=payload.start_time,
            end_time=payload.end_time,
            company_code=company_code,
        )
        if overlapping is not None:
            raise ConflictException(
                "Employee already has a pending or approved overtime request for this time range."
            )

        total_hours = (
            Decimal(str(payload.total_hours))
            if payload.total_hours is not None
            else self._compute_total_hours(payload.start_time, payload.end_time)
        )
        multiplier = (
            Decimal(str(payload.multiplier))
            if payload.multiplier is not None
            else DEFAULT_MULTIPLIERS.get(payload.overtime_type, Decimal("1.50"))
        )

        data = payload.model_dump()
        data["total_hours"] = total_hours
        data["multiplier"] = multiplier
        data["status"] = "pending"
        data["create_by"] = create_by
        data["company_code"] = company_code
        if data.get("reason") is not None:
            data["reason"] = data["reason"].strip() or None

        overtime_request = OvertimeRequest(**data)
        return await self.repo.create(overtime_request)

    async def update_overtime_request(
        self,
        overtime_request_id: UUID,
        payload: OvertimeRequestUpdateRequest,
    ) -> OvertimeRequest:
        overtime_request = await self.get_overtime_request(overtime_request_id)
        if overtime_request.status != "pending":
            raise BadRequestException(
                "Only pending overtime requests can be updated."
            )

        data = payload.model_dump(exclude_unset=True)
        next_date = data.get("overtime_date", overtime_request.overtime_date)
        next_start = data.get("start_time", overtime_request.start_time)
        next_end = data.get("end_time", overtime_request.end_time)

        if next_end <= next_start:
            raise BadRequestException("end_time must be after start_time.")

        overlapping = await self.repo.get_overlapping(
            employee_id=overtime_request.employee_id,
            overtime_date=next_date,
            start_time=next_start,
            end_time=next_end,
            company_code=overtime_request.company_code,
            exclude_id=overtime_request.id,
        )
        if overlapping is not None:
            raise ConflictException(
                "Employee already has a pending or approved overtime request for this time range."
            )

        if "total_hours" not in data and (
            "start_time" in data or "end_time" in data
        ):
            data["total_hours"] = self._compute_total_hours(next_start, next_end)
        elif "total_hours" in data and data["total_hours"] is not None:
            data["total_hours"] = Decimal(str(data["total_hours"]))

        if "multiplier" in data and data["multiplier"] is not None:
            data["multiplier"] = Decimal(str(data["multiplier"]))
        elif "overtime_type" in data and "multiplier" not in data:
            data["multiplier"] = DEFAULT_MULTIPLIERS.get(
                data["overtime_type"], Decimal("1.50")
            )

        if "reason" in data and data["reason"] is not None:
            data["reason"] = data["reason"].strip() or None

        return await self.repo.update(overtime_request, data)

    async def review_overtime_request(
        self,
        overtime_request_id: UUID,
        payload: OvertimeRequestReviewRequest,
        reviewer_id: UUID,
    ) -> OvertimeRequest:
        overtime_request = await self.get_overtime_request(overtime_request_id)
        if overtime_request.status != "pending":
            raise BadRequestException(
                "Only pending overtime requests can be approved or rejected."
            )

        note = payload.review_note.strip() if payload.review_note else None
        return await self.repo.update(
            overtime_request,
            {
                "status": payload.status,
                "reviewed_by": reviewer_id,
                "reviewed_at": datetime.now(timezone.utc),
                "review_note": note,
            },
        )

    async def cancel_overtime_request(
        self, overtime_request_id: UUID
    ) -> OvertimeRequest:
        overtime_request = await self.get_overtime_request(overtime_request_id)
        if overtime_request.status not in ("pending", "approved"):
            raise BadRequestException(
                "Only pending or approved overtime requests can be cancelled."
            )
        return await self.repo.update(overtime_request, {"status": "cancelled"})

    async def delete_overtime_request(self, overtime_request_id: UUID) -> None:
        overtime_request = await self.get_overtime_request(overtime_request_id)
        await self.repo.soft_delete(overtime_request)
