"""London's forecast for today and tomorrow, from Open-Meteo (M1 Decisions 1 and 2).

The only code that calls the web, and only api.open-meteo.com: no key, nothing about her is
sent, and redirects are refused so no other host is ever reached. A good answer is kept in
Django's cache for an hour; a failure gives [] and isn't kept, so the next call tries again.

When WARDROBE_WEATHER_FILE is set (tests, the review's pictures), that saved Open-Meteo
answer is read instead of the web, with no cache.
"""

import json
import os
import urllib.request
from dataclasses import dataclass
from datetime import date
from http.client import HTTPException
from pathlib import Path
from typing import Any
from urllib.parse import urlencode

from django.core.cache import cache
from django.utils import timezone

FIELDS = (
    "weather_code",
    "temperature_2m_max",
    "temperature_2m_min",
    "apparent_temperature_max",
    "apparent_temperature_min",
    "precipitation_sum",
    "precipitation_probability_max",
    "wind_speed_10m_max",
)
URL = "https://api.open-meteo.com/v1/forecast?" + urlencode(
    {
        "latitude": "51.5072",
        "longitude": "-0.1276",
        "timezone": "Europe/London",
        "forecast_days": "2",
        "daily": ",".join(FIELDS),
    }
)
TIMEOUT = 5  # seconds
KEEP_FOR = 60 * 60  # seconds: the service is asked at most about once an hour
MAX_ANSWER = 1_000_000  # bytes: the real answer is under 1 kB


@dataclass(frozen=True)
class DayWeather:
    day: date
    code: int  # WMO weather code
    temp_min: float  # °C
    temp_max: float
    feels_min: float  # apparent temperature, °C
    feels_max: float
    rain_mm: float  # precipitation_sum
    rain_chance: int  # precipitation_probability_max, %
    wind_max: float  # km/h


def get_forecast() -> list[DayWeather]:
    """Today, then tomorrow, in London; [] when the forecast can't be had."""
    if saved := os.environ.get("WARDROBE_WEATHER_FILE"):
        try:
            return _parse(Path(saved).read_bytes())
        except (OSError, ValueError):
            return []
    # The day is in the key, so a forecast kept from before midnight isn't shown as today's.
    key = f"wardrobe.weather.forecast.{timezone.localdate().isoformat()}"
    kept: list[DayWeather] | None = cache.get(key)
    if kept is not None:
        return kept
    try:
        with _open(URL, TIMEOUT) as response:
            if response.status != 200:
                return []
            days = _parse(response.read(MAX_ANSWER))
    except (OSError, ValueError, HTTPException):
        return []
    if days:
        cache.set(key, days, KEEP_FOR)
    return days


def describe(code: int) -> str:
    """The weather in a word, from its WMO code."""
    if code == 0:
        return "Clear"
    if code == 1:
        return "Mostly clear"
    for first, last, word in _WORDS:
        if first <= code <= last:
            return word
    return "Mixed"


_WORDS = (
    (2, 3, "Cloudy"),
    (45, 45, "Fog"),
    (48, 48, "Fog"),
    (51, 57, "Drizzle"),
    (61, 67, "Rain"),
    (71, 77, "Snow"),
    (80, 82, "Showers"),
    (85, 86, "Snow showers"),
    (95, 99, "Thunder"),
)


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """Refuse every redirect: the only host ever called is api.open-meteo.com."""

    def redirect_request(self, *args: Any, **kwargs: Any) -> urllib.request.Request | None:
        return None


_OPENER = urllib.request.build_opener(_NoRedirect)


def _open(url: str, timeout: float) -> Any:
    return _OPENER.open(url, timeout=timeout)


def _parse(body: bytes) -> list[DayWeather]:
    """Open-Meteo's daily answer as DayWeathers; ValueError for anything unexpected."""
    answer = json.loads(body)
    if not isinstance(answer, dict) or not isinstance(answer.get("daily"), dict):
        raise ValueError("no daily forecast")
    daily = answer["daily"]
    columns = [daily.get(name) for name in ("time", *FIELDS)]
    if not all(isinstance(column, list) for column in columns):
        raise ValueError("a daily field is missing")
    return [_day(row) for row in zip(*columns, strict=True)]


def _day(row: tuple[object, ...]) -> DayWeather:
    day, code, t_max, t_min, f_max, f_min, rain, chance, wind = row
    if not isinstance(day, str):
        raise ValueError(f"not a date: {day!r}")
    return DayWeather(
        day=date.fromisoformat(day),
        code=_whole(code),
        temp_min=_number(t_min),
        temp_max=_number(t_max),
        feels_min=_number(f_min),
        feels_max=_number(f_max),
        rain_mm=_number(rain),
        rain_chance=_whole(chance),
        wind_max=_number(wind),
    )


def _number(value: object) -> float:
    # Open-Meteo sends null for a value it doesn't have; bool is an int in Python, so refuse it.
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise ValueError(f"not a number: {value!r}")
    return float(value)


def _whole(value: object) -> int:
    number = _number(value)
    if not number.is_integer():
        raise ValueError(f"not a whole number: {value!r}")
    return int(number)
