from fastapi import APIRouter

from app.api.v1 import (
    attendance,
    attendance_setting,
    check_in_location,
    employee_work_schedule,
    event,
    holiday_calendar,
    leave_request,
    overtime_request,
    work_schedule,
)

router = APIRouter(prefix="/api/v1")
router.include_router(work_schedule.router)
router.include_router(employee_work_schedule.router)
router.include_router(attendance.router)
router.include_router(holiday_calendar.router)
router.include_router(event.router)
router.include_router(event.type_router)
router.include_router(leave_request.router)
router.include_router(leave_request.type_router)
router.include_router(check_in_location.router)
router.include_router(attendance_setting.router)
router.include_router(overtime_request.router)

__all__ = [
    "router",
    "work_schedule",
    "employee_work_schedule",
    "attendance",
    "holiday_calendar",
    "event",
    "leave_request",
    "check_in_location",
    "attendance_setting",
    "overtime_request",
]
