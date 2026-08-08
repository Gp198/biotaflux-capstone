from __future__ import annotations

from datetime import date, timedelta
from typing import Any

import requests


ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"


class OpenMeteoError(RuntimeError):
    pass


def get_daily_climate_context(latitude: float, longitude: float, event_date: str) -> dict[str, Any]:
    """Fetch daily temperature/precipitation context around a signal date.

    This is optional contextual evidence. BiotaFlux never treats weather correlation as
    proof that climate caused a biodiversity observation shift.
    """
    d = date.fromisoformat(event_date)
    start = (d - timedelta(days=3)).isoformat()
    end = (d + timedelta(days=3)).isoformat()
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": start,
        "end_date": end,
        "daily": "temperature_2m_mean,precipitation_sum",
        "timezone": "UTC",
    }
    try:
        r = requests.get(ARCHIVE_URL, params=params, timeout=25)
        r.raise_for_status()
        return r.json()
    except requests.RequestException as exc:
        raise OpenMeteoError(f"Open-Meteo request failed: {exc}") from exc
