from datetime import date

import httpx
from fastapi import HTTPException, status

NAGER_HOLIDAYS_URL = "https://date.nager.at/api/v3/PublicHolidays"


async def fetch_cambodia_holidays(
    year: int,
    country_code: str = "KH",
    timeout: float = 10.0,
) -> list[dict[str, object]]:
    """Fetch official public holidays for a given year from the Nager.Date API."""
    url = f"{NAGER_HOLIDAYS_URL}/{year}/{country_code}"
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.get(url)
    except httpx.RequestError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Holiday API unavailable: {exc}",
        ) from exc

    if response.status_code in (status.HTTP_204_NO_CONTENT, status.HTTP_404_NOT_FOUND):
        return []

    if response.is_error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Holiday API returned status {response.status_code}.",
        )

    items = response.json()
    if not isinstance(items, list):
        return []

    results: list[dict[str, object]] = []
    for item in items:
        if not isinstance(item, dict) or not item.get("date"):
            continue
        en_name = str(item.get("name") or "").strip()
        local_name = str(item.get("localName") or "").strip()
        if local_name and en_name and local_name != en_name:
            display_name = f"{local_name} ({en_name})"
        else:
            display_name = local_name or en_name or "Public Holiday"

        results.append(
            {
                "name": display_name[:120],
                "holiday_date": date.fromisoformat(str(item["date"])),
                "holiday_type": "public",
                "is_paid": True,
                "is_recurring": bool(item.get("fixed", False)),
            }
        )

    return results
