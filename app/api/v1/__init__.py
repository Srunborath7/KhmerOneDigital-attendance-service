from fastapi import APIRouter

from app.api.v1 import work_schedule

router = APIRouter(prefix="/api/v1")
router.include_router(work_schedule.router)

__all__ = ["router", "work_schedule"]
