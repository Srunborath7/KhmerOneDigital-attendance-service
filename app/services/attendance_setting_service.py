from uuid import UUID

from app.core.exception import (
    BadRequestException,
    ConflictException,
    NotFoundException,
)
from app.domain.setting.model import AttendanceSetting
from app.domain.setting.schema import (
    AttendanceSettingCreateRequest,
    AttendanceSettingUpdateRequest,
)
from app.repositories.attendance_setting_repository import AttendanceSettingRepository
from app.repositories.work_schedule_repository import WorkScheduleRepository
from app.services.base.base_service import BaseService


class AttendanceSettingService(
    BaseService[AttendanceSetting, AttendanceSettingRepository]
):
    """Business logic for AttendanceSetting management."""

    def __init__(
        self,
        repo: AttendanceSettingRepository,
        work_schedule_repo: WorkScheduleRepository | None = None,
    ) -> None:
        super().__init__(repo, entity_name="AttendanceSetting")
        self.work_schedule_repo = work_schedule_repo

    async def _validate_work_schedule(self, work_schedule_id: UUID | None) -> None:
        if work_schedule_id is not None and self.work_schedule_repo is not None:
            ws = await self.work_schedule_repo.get_active_by_id(work_schedule_id)
            if ws is None:
                raise BadRequestException("Default work schedule not found.")

    async def get_setting(self, setting_id: UUID) -> AttendanceSetting:
        setting = await self.repo.get_active_by_id(setting_id)
        if setting is None:
            raise NotFoundException("Attendance setting not found.")
        return setting

    async def get_effective_setting(
        self,
        company_code: str | None = None,
        branch_id: UUID | None = None,
    ) -> AttendanceSetting:
        setting = await self.repo.get_effective(
            company_code=company_code,
            branch_id=branch_id,
        )
        if setting is None:
            raise NotFoundException("No active attendance setting configured.")
        return setting

    async def list_settings(
        self,
        skip: int = 0,
        limit: int = 100,
        branch_id: UUID | None = None,
        is_active: bool | None = None,
        company_code: str | None = None,
    ) -> list[AttendanceSetting]:
        return await self.repo.list_active(
            skip=skip,
            limit=limit,
            branch_id=branch_id,
            is_active=is_active,
            company_code=company_code,
        )

    async def create_setting(
        self,
        payload: AttendanceSettingCreateRequest,
        create_by: UUID,
        company_code: str | None = None,
    ) -> AttendanceSetting:
        existing = await self.repo.get_by_scope(
            company_code=company_code,
            branch_id=payload.branch_id,
        )
        if existing is not None:
            raise ConflictException(
                "An attendance setting already exists for this scope."
            )

        await self._validate_work_schedule(payload.default_work_schedule_id)

        data = payload.model_dump()
        data["create_by"] = create_by
        data["company_code"] = company_code
        setting = AttendanceSetting(**data)
        return await self.repo.create(setting)

    async def update_setting(
        self,
        setting_id: UUID,
        payload: AttendanceSettingUpdateRequest,
    ) -> AttendanceSetting:
        setting = await self.get_setting(setting_id)
        data = payload.model_dump(exclude_unset=True)

        if "branch_id" in data:
            existing = await self.repo.get_by_scope(
                company_code=setting.company_code,
                branch_id=data["branch_id"],
                exclude_id=setting.id,
            )
            if existing is not None:
                raise ConflictException(
                    "An attendance setting already exists for this scope."
                )

        if "default_work_schedule_id" in data:
            await self._validate_work_schedule(data["default_work_schedule_id"])

        next_auto = data.get("auto_check_out_enabled", setting.auto_check_out_enabled)
        next_auto_time = data.get("auto_check_out_time", setting.auto_check_out_time)
        if next_auto and next_auto_time is None:
            raise BadRequestException(
                "auto_check_out_time is required when auto_check_out_enabled is True."
            )

        next_geofence = data.get("enforce_geofence", setting.enforce_geofence)
        next_gps = data.get("require_gps", setting.require_gps)
        if next_geofence and not next_gps:
            raise BadRequestException(
                "require_gps must be True when enforce_geofence is enabled."
            )

        return await self.repo.update(setting, data)

    async def delete_setting(self, setting_id: UUID) -> None:
        setting = await self.get_setting(setting_id)
        await self.repo.soft_delete(setting)
