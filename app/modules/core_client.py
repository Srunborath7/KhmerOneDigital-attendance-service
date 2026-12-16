from typing import Any
from uuid import UUID

import httpx
from fastapi import HTTPException, status

from app.core.config import settings


class CoreServiceClient:
    """HTTP client for communicating with KhmerOneDigital-core-service."""

    def __init__(self, base_url: str | None = None, timeout: float = 10.0) -> None:
        self.base_url = (base_url or settings.CORE_SERVICE_URL).rstrip("/")
        self.timeout = timeout

    async def get_my_employee(self, bearer_token: str) -> dict[str, Any]:
        headers = {"Authorization": f"Bearer {bearer_token}"}
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.base_url}/api/v1/employees/me",
                    headers=headers,
                )
        except httpx.RequestError as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Core service unavailable: {exc}",
            ) from exc

        if response.is_error:
            detail = "Failed to resolve employee profile."
            try:
                detail = response.json().get("detail", detail)
            except Exception:
                pass
            raise HTTPException(
                status_code=(
                    status.HTTP_502_BAD_GATEWAY
                    if response.status_code >= 500
                    else response.status_code
                ),
                detail=detail,
            )

        payload = response.json()
        employee = payload.get("data") if isinstance(payload, dict) else None
        if not isinstance(employee, dict) or not employee.get("id"):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Employee profile not found for current user.",
            )
        return employee

    async def get_my_employee_id(self, bearer_token: str) -> UUID:
        employee = await self.get_my_employee(bearer_token)
        return UUID(str(employee["id"]))
