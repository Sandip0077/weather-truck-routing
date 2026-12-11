"""Open-Meteo client: chunked coordinate batches, cache and bounded retries."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from time import sleep

import requests
from django.conf import settings
from django.core.cache import cache

URL = "https://api.open-meteo.com/v1/forecast"
MAX_COORDINATES_PER_REQUEST = 20
MAX_PARALLEL_REQUESTS = 2


class ForecastHorizonError(ValueError):
    pass


class WeatherProviderError(RuntimeError):
    pass


def _request(
    coords: list[tuple[float, float]], start: datetime, end: datetime
) -> list[dict]:
    params = {
        "latitude": ",".join(str(y) for x, y in coords),
        "longitude": ",".join(str(x) for x, y in coords),
        "hourly": "wind_speed_10m,wind_gusts_10m,rain,showers,snowfall",
        "wind_speed_unit": "mph",
        "precipitation_unit": "inch",
        "timezone": "UTC",
        # Fetch exactly the hours needed for this analysis instead of a full
        # 16-day forecast for every corridor point.
        "start_date": start.date().isoformat(),
        "end_date": end.date().isoformat(),
    }
    for attempt in range(4):
        try:
            response = requests.get(
                URL,
                params=params,
                headers={"User-Agent": "weather-truck-routing/1.0"},
                timeout=(3, 15),
            )
            if response.status_code == 429:
                retry_after = response.headers.get("Retry-After")
                delay = (
                    float(retry_after)
                    if retry_after and retry_after.isdigit()
                    else 1.5 * (2**attempt)
                )
                if attempt == 3:
                    raise WeatherProviderError(
                        "The weather provider is busy. Please wait a moment and try again."
                    )
                sleep(min(delay, 12))
                continue
            response.raise_for_status()
            data = response.json()
            return data if isinstance(data, list) else [data]
        except requests.RequestException:
            if attempt == 3:
                raise WeatherProviderError("Weather data could not be retrieved.")
            sleep(0.25 * (2**attempt))
    return []


def weather_at(points: list[tuple[float, float, datetime]]) -> list[dict]:
    def cache_key(lon: float, lat: float, hour: datetime) -> str:
        return (
            f"weather:{lat:.1f}:{lon:.1f}:{hour.astimezone(UTC).strftime('%Y%m%d%H')}"
        )

    needed: dict[tuple[float, float], set[datetime]] = {}
    for lon, lat, at in points:
        hour = at.astimezone(UTC).replace(minute=0, second=0, microsecond=0)
        needed.setdefault((round(lon, 1), round(lat, 1)), set()).update(
            (hour, hour + timedelta(hours=1))
        )
    missing = [
        coordinate
        for coordinate, hours in needed.items()
        if any(cache.get(cache_key(*coordinate, hour)) is None for hour in hours)
    ]
    groups = [
        missing[i : i + MAX_COORDINATES_PER_REQUEST]
        for i in range(0, len(missing), MAX_COORDINATES_PER_REQUEST)
    ]
    responses: dict[tuple[float, float], dict] = {}
    start = min(hour for hours in needed.values() for hour in hours)
    end = max(hour for hours in needed.values() for hour in hours)
    with ThreadPoolExecutor(max_workers=MAX_PARALLEL_REQUESTS) as pool:
        requests_for_groups = [
            pool.submit(_request, group, start, end) for group in groups
        ]
        for group, request in zip(groups, requests_for_groups):
            data = request.result()
            responses.update(dict(zip(group, data)))
    for (lon, lat), data in responses.items():
        hourly = data["hourly"]
        for index, stamp in enumerate(hourly["time"]):
            hour = datetime.fromisoformat(stamp).replace(tzinfo=UTC)
            if hour in needed[(lon, lat)]:
                cache.set(
                    cache_key(lon, lat, hour),
                    {
                        name: hourly[name][index]
                        for name in (
                            "wind_speed_10m",
                            "wind_gusts_10m",
                            "rain",
                            "showers",
                            "snowfall",
                        )
                    },
                    settings.WEATHER_CACHE_TTL_SECONDS,
                )
    output = []
    for lon, lat, at in points:
        hour = at.astimezone(UTC).replace(minute=0, second=0, microsecond=0)
        left = cache.get(cache_key(round(lon, 1), round(lat, 1), hour))
        right = cache.get(
            cache_key(round(lon, 1), round(lat, 1), hour + timedelta(hours=1))
        )
        if left is None or right is None:
            raise ForecastHorizonError(
                "Departure or ETA is outside the Open-Meteo forecast horizon."
            )
        f = at.minute / 60 + at.second / 3600

        def blend(
            name: str,
            left_data: dict = left,
            right_data: dict = right,
            fraction: float = f,
        ) -> float:
            return (
                float(left_data[name])
                + (float(right_data[name]) - float(left_data[name])) * fraction
            )

        output.append(
            {
                "wind_mph": blend("wind_speed_10m"),
                "wind_gust_mph": blend("wind_gusts_10m"),
                "rain_in_hr": blend("rain") + blend("showers"),
                "snow_in_hr": blend("snowfall"),
            }
        )
    return output
