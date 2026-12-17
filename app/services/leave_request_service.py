from datetime import date, datetime, timezone
from decimal import Decimal
from uuid import UUID

from app.core.exception import (
    BadRequestException,
    ConflictException,
    NotFoundException,
)
from app.domain.leave_request.model import LeaveRequest, LeaveType
from app.domain.leave_request.schema import (
    LeaveRequestCreateRequest,
    LeaveRequestReviewRequest,
    LeaveRequestUpdateRequest,
    LeaveTypeCreateRequest,
    LeaveTypeUpdateRequest,
)
from app.repositories.leave_request_repository import (
    LeaveRequestRepository,
    LeaveTypeRepository,
)
from app.services.base.base_service import BaseService


class LeaveTypeService(BaseService[LeaveType, LeaveTypeRepository]):
    """Business logic for LeaveType management."""

    def __init__(self, repo: LeaveTypeRepository) -> None:
        super().__init__(repo, entity_name="LeaveType")

    async def get_leave_type(self, leave_type_id: UUID) -> LeaveType:
        leave_type = await self.repo.get_active_by_id(leave_type_id)
        if leave_type is None:
            raise NotFoundException("Leave type not found.")
        return leave_type

    async def list_leave_types(
        self,
        skip: int = 0,
        limit: int = 100,
        is_active: bool | None = None,
        company_code: str | None = None,
    ) -> list[LeaveType]:
        return await self.repo.list_active(
            skip=skip,
            limit=limit,
            is_active=is_active,
            company_code=company_code,
        )

    async def create_leave_type(
        self,
        payload: LeaveTypeCreateRequest,
        create_by: UUID,
        company_code: str | None = None,
    ) -> LeaveType:
        name = payload.name.strip()
        existing = await self.repo.get_by_name(name, company_code=company_code)
        if existing is not None:
            raise ConflictException("Leave type name already exists.")

        data = payload.model_dump()
        data["name"] = name
        data["create_by"] = create_by
        data["company_code"] = company_code
        leave_type = LeaveType(**data)
        return await self.repo.create(leave_type)

    async def update_leave_type(
        self,
        leave_type_id: UUID,
        payload: LeaveTypeUpdateRequest,
    ) -> LeaveType:
        leave_type = await self.get_leave_type(leave_type_id)
        data = payload.model_dump(exclude_unset=True)

        if "name" in data and data["name"] is not None:
            data["name"] = data["name"].strip()
            existing = await self.repo.get_by_name(
                data["name"],
                company_code=leave_type.company_code,
                exclude_id=leave_type.id,
            )
            if existing is not None:
                raise ConflictException("Leave type name already exists.")

        return await self.repo.update(leave_type, data)

    async def delete_leave_type(self, leave_type_id: UUID) -> None:
        leave_type = await self.get_leave_type(leave_type_id)
        await self.repo.soft_delete(leave_type)


class LeaveRequestService(BaseService[LeaveRequest, LeaveRequestRepository]):
    """Business logic for LeaveRequest management."""

    def __init__(
        self,
        repo: LeaveRequestRepository,
        leave_type_repo: LeaveTypeRepository,
    ) -> None:
        super().__init__(repo, entity_name="LeaveRequest")
        self.leave_type_repo = leave_type_repo

    @staticmethod
    def _compute_total_days(
        start_date: date,
        end_date: date,
        is_half_day: bool,
    ) -> Decimal:
        if is_half_day:
            return Decimal("0.5")
        return Decimal(str((end_date - start_date).days + 1))

    async def _require_leave_type(self, leave_type_id: UUID) -> LeaveType:
        leave_type = await self.leave_type_repo.get_active_by_id(leave_type_id)
        if leave_type is None:
            raise BadRequestException("Leave type not found.")
        if not leave_type.is_active:
            raise BadRequestException("Selected leave type is inactive.")
        return leave_type

    async def get_leave_request(self, leave_request_id: UUID) -> LeaveRequest:
        leave_request = await self.repo.get_active_by_id(leave_request_id)
        if leave_request is None:
            raise NotFoundException("Leave request not found.")
        return leave_request

    async def list_leave_requests(
        self,
        skip: int = 0,
        limit: int = 100,
        employee_id: UUID | None = None,
        leave_type_id: UUID | None = None,
        status: str | None = None,
        branch_id: UUID | None = None,
        department_id: UUID | None = None,
        start_from: date | None = None,
        end_to: date | None = None,
        company_code: str | None = None,
    ) -> list[LeaveRequest]:
        return await self.repo.list_active(
            skip=skip,
            limit=limit,
            employee_id=employee_id,
            leave_type_id=leave_type_id,
            status=status,
            branch_id=branch_id,
            department_id=department_id,
            start_from=start_from,
            end_to=end_to,
            company_code=company_code,
        )

    async def create_leave_request(
        self,
        payload: LeaveRequestCreateRequest,
        create_by: UUID,
        company_code: str | None = None,
    ) -> LeaveRequest:
        leave_type = await self._require_leave_type(payload.leave_type_id)

        if leave_type.requires_attachment and not payload.attachment_url:
            raise BadRequestException(
                "Attachment is required for this leave type."
            )

        total_days = (
            Decimal(str(payload.total_days))
            if payload.total_days is not None
            else self._compute_total_days(
                payload.start_date,
                payload.end_date,
                payload.is_half_day,
            )
        )

        overlapping = await self.repo.get_overlapping(
            employee_id=payload.employee_id,
            start_date=payload.start_date,
            end_date=payload.end_date,
            company_code=company_code,
        )
        if overlapping is not None:
            raise ConflictException(
                "Employee already has a pending or approved leave request for these dates."
            )

        if leave_type.default_days_per_year > 0:
            used_days = await self.repo.sum_used_days(
                employee_id=payload.employee_id,
                leave_type_id=leave_type.id,
                year=payload.start_date.year,
                company_code=company_code,
            )
            if used_days + total_days > leave_type.default_days_per_year:
                raise BadRequestException(
                    f"Insufficient leave balance. Remaining: "
                    f"{leave_type.default_days_per_year - used_days} day(s)."
                )

        data = payload.model_dump()
        data["total_days"] = total_days
        data["status"] = "pending"
        data["create_by"] = create_by
        data["company_code"] = company_code
        if data.get("reason") is not None:
            data["reason"] = data["reason"].strip() or None

        leave_request = LeaveRequest(**data)
        return await self.repo.create(leave_request)

    async def update_leave_request(
        self,
        leave_request_id: UUID,
        payload: LeaveRequestUpdateRequest,
    ) -> LeaveRequest:
        leave_request = await self.get_leave_request(leave_request_id)
        if leave_request.status != "pending":
            raise BadRequestException("Only pending leave requests can be updated.")

        data = payload.model_dump(exclude_unset=True)
        next_type_id = data.get("leave_type_id", leave_request.leave_type_id)
        leave_type = await self._require_leave_type(next_type_id)

        next_start = data.get("start_date", leave_request.start_date)
        next_end = data.get("end_date", leave_request.end_date)
        next_half = data.get("is_half_day", leave_request.is_half_day)
        next_period = data.get("half_day_period", leave_request.half_day_period)

        if next_end < next_start:
            raise BadRequestException("end_date must be on or after start_date.")
        if next_half:
            if next_end != next_start:
                raise BadRequestException(
                    "Half-day leave must have start_date equal to end_date."
                )
            if not next_period:
                raise BadRequestException(
                    "half_day_period is required for half-day leave."
                )
        else:
            data["half_day_period"] = None

        next_attachment = data.get("attachment_url", leave_request.attachment_url)
        if leave_type.requires_attachment and not next_attachment:
            raise BadRequestException("Attachment is required for this leave type.")

        overlapping = await self.repo.get_overlapping(
            employee_id=leave_request.employee_id,
            start_date=next_start,
            end_date=next_end,
            company_code=leave_request.company_code,
            exclude_id=leave_request.id,
        )
        if overlapping is not None:
            raise ConflictException(
                "Employee already has a pending or approved leave request for these dates."
            )

        if "total_days" not in data and (
            "start_date" in data or "end_date" in data or "is_half_day" in data
        ):
            data["total_days"] = self._compute_total_days(
                next_start, next_end, next_half
            )

        next_total = Decimal(str(data.get("total_days", leave_request.total_days)))
        if leave_type.default_days_per_year > 0:
            used_days = await self.repo.sum_used_days(
                employee_id=leave_request.employee_id,
                leave_type_id=leave_type.id,
                year=next_start.year,
                company_code=leave_request.company_code,
                exclude_id=leave_request.id,
            )
            if used_days + next_total > leave_type.default_days_per_year:
                raise BadRequestException(
                    f"Insufficient leave balance. Remaining: "
                    f"{leave_type.default_days_per_year - used_days} day(s)."
                )

        if "reason" in data and data["reason"] is not None:
            data["reason"] = data["reason"].strip() or None

        return await self.repo.update(leave_request, data)

    async def review_leave_request(
        self,
        leave_request_id: UUID,
        payload: LeaveRequestReviewRequest,
        reviewer_id: UUID,
    ) -> LeaveRequest:
        leave_request = await self.get_leave_request(leave_request_id)
        if leave_request.status != "pending":
            raise BadRequestException(
                "Only pending leave requests can be approved or rejected."
            )

        note = payload.review_note.strip() if payload.review_note else None
        return await self.repo.update(
            leave_request,
            {
                "status": payload.status,
                "reviewed_by": reviewer_id,
                "reviewed_at": datetime.now(timezone.utc),
                "review_note": note,
            },
        )

    async def cancel_leave_request(self, leave_request_id: UUID) -> LeaveRequest:
        leave_request = await self.get_leave_request(leave_request_id)
        if leave_request.status not in ("pending", "approved"):
            raise BadRequestException(
                "Only pending or approved leave requests can be cancelled."
            )
        return await self.repo.update(leave_request, {"status": "cancelled"})

    async def delete_leave_request(self, leave_request_id: UUID) -> None:
        leave_request = await self.get_leave_request(leave_request_id)
        await self.repo.soft_delete(leave_request)
